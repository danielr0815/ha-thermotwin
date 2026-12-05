"""Private, generation-bound journal of observations from the commissioned virtual plant."""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import closing
from datetime import timedelta

from .learning_data import LearningBlock, LearningManifest, decode_sample
from .observe_quality import utc, utc_text

OUTBOX_LIMIT = 4096
EXPIRED_REFERENCE = "learning_reference_expired_by_retention"
CHANGED_REFERENCE = "learning_reference_evidence_changed"
_HOUR = timedelta(hours=1)
_DAY = 24 * _HOUR
_REFERENCE_SPAN = 4 * _DAY - _HOUR


def _reference_start(first):
    observed = utc(first)
    hour = observed.replace(minute=0, second=0, microsecond=0)
    return hour if hour == observed else hour + _HOUR


def encode_outbox(draft):
    rows, dropped = draft
    return {"rows": [{"generation": generation, "sample": sample.as_dict()}
                     for (generation, _), sample in rows.items()], "dropped": dropped}


def decode_outbox(data):
    if data is None:
        return {}, 0
    rows, dropped = data["rows"], data["dropped"]
    if (not isinstance(rows, list) or len(rows) > OUTBOX_LIMIT
            or type(dropped) is not int or dropped < 0):
        raise ValueError("invalid learning history outbox")
    pending = {}
    for row in rows:
        generation = row["generation"]
        if not isinstance(generation, str) or not generation.strip():
            raise ValueError("invalid learning history generation")
        sample = decode_sample(row["sample"])
        key = generation, sample.at
        if key in pending:
            raise ValueError("learning history outbox has duplicate receipts")
        pending[key] = sample
    return pending, dropped


class LearningJournal:
    """Commit receipts after HA commits a simulator transition. Rolled-back drafts never enter history."""

    def __init__(self, path):
        self.path = path

    def _open(self):
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        if self.path.stat().st_mode & 0o077:
            raise PermissionError("Learning journal must be private (mode 0600)")
        db = sqlite3.connect(self.path, timeout=5)
        try:
            db.execute("""CREATE TABLE IF NOT EXISTS samples (
                generation TEXT NOT NULL, at TEXT NOT NULL, record TEXT NOT NULL,
                PRIMARY KEY (generation, at))""")
            db.execute("""CREATE TABLE IF NOT EXISTS reference_anchors (
                generation TEXT NOT NULL PRIMARY KEY, start_at TEXT NOT NULL, end_at TEXT NOT NULL,
                block_id TEXT, expired INTEGER NOT NULL DEFAULT 0 CHECK (expired IN (0, 1)))""")
        except sqlite3.Error:
            db.close()
            raise
        return db

    def append(self, generation, samples):
        self.append_rows(((generation, sample.at), sample) for sample in samples)

    def append_rows(self, entries):
        def rows():
            for (generation, _), sample in entries:
                yield generation, utc_text(sample.at), json.dumps(sample.as_dict(), separators=(",", ":"), allow_nan=False)
        with closing(self._open()) as db, db:
            # One immutable origin per generation. A later receipt can't rewrite an issued snapshot.
            db.executemany("INSERT OR IGNORE INTO samples VALUES (?, ?, ?)", rows())

    def stats(self, generation, through, after=None):
        through = utc_text(utc(through))
        with closing(self._open()) as db, db:
            db.execute("BEGIN")
            first, last, total = db.execute(
                "SELECT min(at), max(at), count(*) FROM samples WHERE generation=? AND at<=?",
                (generation, through),
            ).fetchone()
            fresh = db.execute(
                "SELECT COUNT(*) FROM samples WHERE generation=? AND at>? AND at<=? "
                "AND json_extract(record,'$.source_status')='synthetic'",
                (generation, utc_text(utc(after)) if after is not None else "", through),
            ).fetchone()[0]
            anchor = self._reference_anchor(db, generation)
        status = EXPIRED_REFERENCE if anchor and anchor[3] else "frozen" if anchor and anchor[2] else "not_frozen"
        return {"first": first, "last": last, "samples": total, "new_valid_samples": fresh,
                "reference_status": status}

    @staticmethod
    def _reference_anchor(db, generation):
        return db.execute("""SELECT start_at, end_at, block_id, expired
                             FROM reference_anchors WHERE generation = ?""", (generation,)).fetchone()

    @staticmethod
    def _block(db, generation, role, start, end):
        rows = db.execute("SELECT record FROM samples WHERE generation=? AND at BETWEEN ? AND ? ORDER BY at",
                          (generation, utc_text(start), utc_text(end)))
        samples = tuple(sample for row in rows if start <= (sample := decode_sample(json.loads(row[0]))).at <= end)
        return LearningBlock(role, start, end, samples, "virtual_plant", "synthetic")

    def _seal_reference(self, db, generation, block, anchor):
        if anchor and (utc(anchor[0]) != block.start or utc(anchor[1]) != block.end
                       or (anchor[2] is not None and anchor[2] != block.block_id)):
            raise ValueError(CHANGED_REFERENCE)
        if anchor is None:
            self._pin_reference(db, generation, block.start)
        if anchor is None or anchor[2] is None:
            db.execute("""UPDATE reference_anchors SET block_id = ?
                          WHERE generation = ? AND block_id IS NULL""", (block.block_id, generation))

    def require_reference(self, generation, expected):
        """Verify the candidate's exact reference and seal an intact legacy block atomically."""
        start, end = utc(expected["start"]), utc(expected["end"])
        if _reference_start(start) != start or end != start + _REFERENCE_SPAN:
            raise ValueError(CHANGED_REFERENCE)
        with closing(self._open()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            anchor = self._reference_anchor(db, generation)
            if anchor and anchor[3]:
                raise ValueError(EXPIRED_REFERENCE)
            block = self._block(db, generation, "reference", start, end)
            if block.as_dict() != expected:
                raise ValueError(CHANGED_REFERENCE)
            self._seal_reference(db, generation, block, anchor)
            return block.block_id

    @staticmethod
    def _pin_reference(db, generation, start):
        db.execute("""INSERT OR IGNORE INTO reference_anchors (generation, start_at, end_at)
                      VALUES (?, ?, ?)""",
                   (generation, utc_text(start), utc_text(start + _REFERENCE_SPAN)))

    def prune(self, before):
        """Pin legacy generations and mark evidence loss in the same commit as deletion."""
        cutoff = utc_text(utc(before))
        with closing(self._open()) as db, db:
            db.execute("PRAGMA secure_delete = ON")
            db.execute("BEGIN IMMEDIATE")
            unpinned = db.execute("""
                SELECT samples.generation, min(samples.at)
                FROM samples LEFT JOIN reference_anchors USING (generation)
                WHERE reference_anchors.generation IS NULL AND julianday(samples.at) < julianday(?)
                GROUP BY samples.generation
            """, (cutoff,)).fetchall()
            for generation, first in unpinned:
                self._pin_reference(db, generation, _reference_start(first))
            db.execute("""
                UPDATE reference_anchors SET expired = 1
                WHERE expired = 0 AND EXISTS (
                    SELECT 1 FROM samples WHERE samples.generation = reference_anchors.generation
                    AND samples.at BETWEEN reference_anchors.start_at AND reference_anchors.end_at
                    AND julianday(samples.at) < julianday(?)
                )
            """, (cutoff,))
            db.execute("DELETE FROM samples WHERE julianday(at) < julianday(?)", (cutoff,))

    def manifest(self, generation, profile, through):
        """Keep the original reference panel fixed as rolling training and holdout blocks advance."""
        with closing(self._open()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            anchor = self._reference_anchor(db, generation)
            if anchor and anchor[3]:
                raise ValueError(EXPIRED_REFERENCE)
            first, last = db.execute("""SELECT min(at), max(at) FROM samples
                                        WHERE generation = ? AND at <= ?""",
                                     (generation, utc_text(utc(through)))).fetchone()
            if not first:
                raise ValueError("insufficient_learning_history")
            reference_start = utc(anchor[0]) if anchor else _reference_start(first)
            reference = reference_start, reference_start + _REFERENCE_SPAN
            if anchor and utc(anchor[1]) != reference[1]:
                raise ValueError(CHANGED_REFERENCE)
            last = utc(last).replace(minute=0, second=0, microsecond=0)
            # Disjoint by construction. The final hour in each block is a measured target.
            cuts = {"reference": reference,
                    "training": (last - 21 * _DAY + _HOUR, last - 18 * _DAY),
                    "selection": (last - 18 * _DAY + _HOUR, last - 14 * _DAY),
                    "end": (last - 14 * _DAY + _HOUR, last)}
            if reference[1] >= cuts["training"][0]:
                raise ValueError("insufficient_learning_history")
            blocks = {role: self._block(db, generation, role, start, end) for role, (start, end) in cuts.items()}
            manifest = LearningManifest(profile, **blocks)
            self._seal_reference(db, generation, manifest.reference, anchor)
        return manifest
