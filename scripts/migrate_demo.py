"""Copy the stopped loopback demo to a fresh Home Assistant Container config."""

import argparse
from contextlib import closing
import fcntl
import filecmp
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile


ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'thermotwin'
MARKER = '.heating-container-v1'
CORE = {'name': 'Virtuelle Heizungsdemo', 'language': 'de', 'time_zone': 'Europe/Berlin', 'unit_system': 'metric'}
REQUIRED = ('.storage/auth', '.storage/auth_provider.homeassistant', '.storage/onboarding',
            '.storage/core.config_entries', '.storage/http', 'home-assistant_v2.db')


def _check_tree(directory, allowed_link=None):
    for child in directory.rglob('*'):
        if child == allowed_link:
            continue
        if child.is_symlink() or not (child.is_dir() or child.is_file()):
            raise ValueError(f'Nicht unterstützter Dateityp im Demo-Verzeichnis: {child.name}')


def check_config(source, *, native=False):
    config = json.loads((source / 'configuration.yaml').read_text())
    if set(config) != {'homeassistant', 'recorder', 'frontend', 'history'} or config['homeassistant'] != CORE:
        raise ValueError('Nur die lokale virtuelle Heizungsdemo kann übernommen werden.')
    if config['frontend'] != {} or config['history'] != {} or config['recorder'] != {'commit_interval': 1}:
        raise ValueError('Die Ausgangskonfiguration entspricht nicht der lokalen Demo.')
    store = json.loads((source / '.storage/http').read_text())['data']
    if (store['pending'] is not None or not store['yaml_migration_done']
            or store['stable']['server_host'] != ['127.0.0.1'] or store['stable']['server_port'] != 18123):
        raise ValueError('Der bestätigte lokale HTTP-Endpunkt fehlt.')
    for relative in REQUIRED:
        path = source / relative
        if not path.is_file() or path.is_symlink() or path.stat().st_size == 0:
            raise ValueError(f'Erforderliche Demodatei fehlt: {relative}')
    if native:
        component = source / 'custom_components' / DOMAIN
        marker = source / MARKER
        if (marker.is_symlink() or not marker.is_file() or marker.read_text() != DOMAIN + '\n'
                or component.parent.is_symlink() or component.is_symlink() or not component.is_dir()):
            raise ValueError('Ein vollständig migriertes, natives Integrationsverzeichnis ist erforderlich.')


def copy_config(source, destination, component):
    """Keep the old config intact and publish the verified copy in one rename."""
    if source.is_symlink() or destination.exists() or destination.is_symlink():
        raise ValueError('Quelle muss lokal und Ziel neu sein.')
    source = source.resolve(strict=True)
    if source in destination.resolve().parents:
        raise ValueError('Ziel muss außerhalb der Quelle liegen.')
    components = source / 'custom_components'
    old_component = components / DOMAIN
    if (components.is_symlink() or not old_component.is_symlink()
            or old_component.resolve() != (ROOT / 'custom_components' / DOMAIN).resolve()
            or list(components.iterdir()) != [old_component]):
        raise ValueError('Unerwartetes Integrationsverzeichnis.')
    if component.is_symlink() or json.loads((component / 'manifest.json').read_text())['domain'] != DOMAIN:
        raise ValueError('Das Integrationspaket stimmt nicht überein.')
    _check_tree(component)
    if (source / '.ha_run.lock').is_symlink():
        raise ValueError('Ungültige HA-Sperrdatei.')
    with (source / '.ha_run.lock').open('rb') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError('Die Quelldemo läuft noch.') from error
        _check_tree(source, old_component)
        check_config(source)
        entries = json.loads((source / '.storage/core.config_entries').read_text())['data']['entries']
        domains = [entry['domain'] for entry in entries]
        if domains.count(DOMAIN) != 1 or set(domains) - {DOMAIN, 'analytics', 'shopping_list'}:
            raise ValueError('Die Ausgangsdemo enthält zusätzliche Integrationen.')
        with tempfile.TemporaryDirectory(dir=destination.parent, prefix='.migration-') as tmp:
            copy = Path(tmp) / 'config'
            copy.mkdir(mode=0o700)
            for path in source.iterdir():
                if path.name in ('.ha_run.lock', 'custom_components'):
                    continue
                if path.is_dir():
                    shutil.copytree(path, copy / path.name)
                else:
                    shutil.copy2(path, copy / path.name)
            shutil.copytree(component, copy / 'custom_components' / DOMAIN,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            for path in source.rglob('*'):
                relative = path.relative_to(source)
                if relative.parts[0] in ('custom_components', '.ha_run.lock') or not path.is_file():
                    continue
                if not filecmp.cmp(path, copy / relative, shallow=False):
                    raise ValueError('Die kopierten Demodaten stimmen nicht bytegenau überein.')
            for db in copy.rglob('*'):
                if db.suffix in {'.db', '.sqlite', '.sqlite3'}:
                    with closing(sqlite3.connect(db.absolute().as_uri() + '?mode=ro', uri=True)) as conn:
                        if conn.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
                            raise ValueError('SQLite-Integritätsprüfung fehlgeschlagen.')
            (copy / MARKER).write_text(DOMAIN + '\n')
            check_config(copy, native=True)
            if destination.exists() or destination.is_symlink():
                raise ValueError('Ziel ist inzwischen belegt.')
            copy.rename(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, nargs='?')
    parser.add_argument('--check', metavar='CONFIG', type=Path)
    parser.add_argument('--source', type=Path, default=ROOT / '.codex-artifacts/ha-demo')
    parser.add_argument('--component', type=Path, help='Geprüftes entpacktes Integrationspaket')
    args = parser.parse_args()
    if args.check is not None:
        check_config(args.check, native=True)
        return
    if args.destination is None or args.component is None:
        parser.error('Zielverzeichnis und geprüftes Integrationspaket (--component) angeben')
    copy_config(args.source, args.destination, args.component)
    print('Lokale Demo kopiert und Datenbanken geprüft.')


if __name__ == '__main__':
    main()
