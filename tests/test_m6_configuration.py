"""Portable configuration, commissioning boundaries and atomic HA imports."""

from copy import deepcopy
from datetime import timedelta
import json
import unittest

import pytest
import test_m1_ha as ha_checks
from homeassistant.auth.const import GROUP_ID_USER

from custom_components.thermotwin.planning_configuration import export_configuration, import_configuration
from custom_components.thermotwin.planning_state import ensure_state
from custom_components.thermotwin.simulation import Simulation


PROFILE = {
    "schema_version": 1,
    "rooms": {"main": {"area_m2": 18, "height_m": 2.5}},
    "links": [{"room_a": "main", "room_b": "neighbor", "link_type": "door", "adjacency": "connected",
               "thermal_conductance_w_k": 12.5, "open_exchange_kg_s": 0.035, "open_probability": 0.5,
               "source": "synthetic floorplan and conductance sample", "uncertainty_fraction": 0.3}],
}


def _commissioned():
    sim = Simulation("UTC")
    sim.control_action("commission", {"preset": "reference"}, installation="test")
    sim.control_action("mode", {"mode": "OFF"}, installation="test")
    return sim


def _exception(sim, identifier, start, end):
    return {"id": identifier, "room_ids": ["main"], "priority": 3, "kind": "exception",
            "starts_at": (sim._now + timedelta(seconds=start)).isoformat(),
            "ends_at": (sim._now + timedelta(seconds=end)).isoformat(), "timezone": "UTC", "reason": "fixture",
            "targets": {"main": {"nominal_c": 20.25}}}


def test_m6_full_portable_configuration_round_trip_without_qualified_runtime_state():
    src = _commissioned()
    comfort = src.configuration()
    comfort["programs"][0]["name"] = "Atelier"
    comfort["overrides"] = [_exception(src, "later", 3600, 7200)]
    src.configure(comfort)
    src.control_action("configure", {"settings": {"pump": {"period_s": 2100},
                                                   "environment": {"grace_s": 1080},
                                                   "valves": {"valve_main": {"weight": 0.8}}}}, installation="test")
    src.model_action("enable", {}, 0)
    src.model_action("site", {"profile": PROFILE}, 1)
    src._model_lab.enable_learning(src, "test")
    lab = src._model_lab
    lab.learning.change_generation(src, lab.learning.base, settings={"room_use": {"main": "atelier"}},
                                   reason="fixture")
    ensure_state(src).configure(src, {"horizon_h": 24, "assistance": {
        "anticipation": {"active_enabled": True}, "air": {"quiet_hours": ["22:00", "07:00"]},
    }})
    exported = export_configuration(src, 5)
    archive = json.loads(json.dumps(exported["archive"], allow_nan=False))
    assert archive["controller"]["pump"]["period_s"] == 2100
    assert "safety_qualified" not in archive["controller"]["pump"]
    assert "flow_qualified" not in archive["controller"]["valves"]["valve_main"]
    assert "running_pulse" not in archive["controller"]
    assert archive["comfort"]["overrides"][0]["revision"] == 0
    assert list(archive["comfort"]["overrides"][0]["targets"]["main"]) == ["nominal_c"]
    assert set(archive["learning"]) == {"room_use", "sensor_offsets_k", "fixed_factors"}

    target = _commissioned()
    original_proofs = target._local_control.safety_evidence_at.copy()
    with pytest.raises(ValueError, match="separate confirmation"):
        import_configuration(target.fork(), archive, installation="destination")
    report = import_configuration(target, archive, installation="destination", allow_safety_changes=True)
    assert report["safety_changes"]["valves"]["valve_main"]["weight"] == {"before": 1.0, "after": 0.8}
    model = target._model_lab
    assert model.model.links[0].source == PROFILE["links"][0]["source"]
    assert model.model.links[0].uncertainty_fraction == 0.3
    assert model.learning.registry.active_id == model.learning.registry.base_id
    assert target._local_control.safety_evidence_at == original_proofs
    assert target._local_control.sequence.operating_state == "OFF"
    assert not target._local_control.sequence.pump_on
    actual = json.loads(json.dumps(export_configuration(target, 6)["archive"], allow_nan=False))
    assert actual == archive


def test_m6_archive_skips_active_source_overrides_and_retains_existing_destination_authority():
    source = Simulation("UTC")
    archived = source.configuration()
    archived["overrides"] = [_exception(source, "source-already-active", -30, 1800),
                             _exception(source, "future", 3600, 7200)]
    source.configure(archived)
    target = Simulation("UTC")
    existing = target.configuration()
    existing["overrides"] = [_exception(target, "destination-active", -30, 1800)]
    target.configure(existing)
    saved = target._configuration.overrides[0]
    report = import_configuration(target, export_configuration(source, 1)["archive"], installation="test")
    assert report["skipped_active_overrides"] == ["source-already-active"]
    assert report["retained_local_overrides"] == ["destination-active"]
    assert {item.id for item in target._configuration.overrides} == {"destination-active", "future"}
    assert next(item for item in target._configuration.overrides if item.id == saved.id) == saved


def test_m6_config_does_not_import_proofs_or_bypass_local_commissioning_and_logs_limits():
    source = _commissioned()
    archive = export_configuration(source, 0)["archive"]
    uncommissioned = Simulation("UTC")
    with pytest.raises(ValueError, match="commission the destination"):
        import_configuration(uncommissioned, archive, installation="test")
    legacy = deepcopy(archive)
    legacy["controller"]["pump"]["safety_qualified"] = True
    with pytest.raises(ValueError, match="nonportable pump"):
        import_configuration(source.fork(), legacy, installation="test")
    archive["controller"]["environment"]["surface_limit_c"] = 28
    with pytest.raises(ValueError, match="separate confirmation"):
        import_configuration(source.fork(), archive, installation="test")
    ready = source.fork()
    ready.control_action("mode", {"mode": "READY"}, installation="test")
    with pytest.raises(ValueError, match="confirmed standstill"):
        import_configuration(ready, archive, installation="test", allow_safety_changes=True)
    ready = source.fork()
    report = import_configuration(ready, archive, installation="test", allow_safety_changes=True)
    assert report["safety_changes"]["environment"]["surface_limit_c"] == {"before": 29.0, "after": 28}
    audit = ready._planning.audit[-1]
    assert audit["action"] == "configuration_import"
    assert audit["previous"]["environment"]["surface_limit_c"] == 29.0
    assert audit["current"]["environment"]["surface_limit_c"] == 28
    assert ready._local_control.safety_evidence_at == source._local_control.safety_evidence_at


class TestConfigurationApi(unittest.IsolatedAsyncioTestCase):
    asyncSetUp = ha_checks.HeatingEditorTest.asyncSetUp
    _boot = ha_checks.HeatingEditorTest._boot
    _stop = ha_checks.HeatingEditorTest._stop
    _connect = ha_checks.HeatingEditorTest._connect
    _call = ha_checks.HeatingEditorTest._call

    async def test_admin_export_invalid_atomic_import_and_conflicting_revisions(self):
        state = await self._call("config_export")
        async with self.client.get(self.url + "/thermotwin_ui/planning-configuration.js") as response:
            self.assertEqual(response.status, 200)
            self.assertIn("export function mountConfiguration", await response.text())
        user = await self._connect(GROUP_ID_USER)
        await self._call("config_export", ws=user, error="unauthorized")
        archive = deepcopy(state["archive"])
        archive["comfort"]["programs"][0]["name"] = "Should remain a draft"
        archive["site_model"] = deepcopy(PROFILE)
        archive["site_model"]["links"][0]["uncertainty_fraction"] = -0.5
        await self._call("config_import", payload={"archive": archive, "expected_revisions": state["revisions"]},
                         error="invalid_input")
        self.assertEqual(await self._call("config_export"), state)
        archive["site_model"] = deepcopy(PROFILE)
        archive["comfort"]["programs"][0]["name"] = "Imported"
        outcome = await self._call("config_import", payload={"archive": archive, "expected_revisions": state["revisions"]})
        self.assertEqual(outcome["archive"]["comfort"]["programs"][0]["name"], "Imported")
        self.assertEqual(outcome["archive"]["site_model"], PROFILE)
        self.assertEqual(outcome["revisions"]["configuration"], state["revisions"]["configuration"] + 1)
        self.assertEqual(outcome["revisions"]["model"], state["revisions"]["model"] + 2)
        await self._call("config_import", payload={"archive": archive, "expected_revisions": state["revisions"]},
                         error="conflict")
        self.assertEqual(self.actuator_calls, [])
