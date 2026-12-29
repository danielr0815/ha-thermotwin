"""One vocabulary for the contract export and local regression selection."""
from pathlib import Path

# Most specific prefix first. No catch-all product group: unknown means full.
GROUPS = {
    "frontend": ("heating_panel", "e2e_heating_ha", "panel", "ha_browser_fixture"),
    "freshness": ("observe_quality", "observe_shadow_diagnostics", "shadow_diagnostics"),
    "recorder": ("recorder_", "observe_live_buffer", "observe_forecast_reads", "room_gaps"),
    "storage": ("observe_store", "primary_storage", "project_", "p0_backup", "m7_project_data"),
    "ventilation": ("room_ventilation", "room_recovery", "model_ventilation", "room_reserve"),
    "shadow": ("room_heat_plan", "room_joint_plan", "room_rolling", "room_stability",
               "room_hour", "room_shadow", "shadow", "joint_profile", "stable_profile", "rolling_weather"),
    "forecast": ("observe_forecast", "room_forecast", "room_profile", "room_thermal", "primary_forecast", "p1_"),
    "observe": ("observe_", "history_"),
    "physics": ("fast_physics", "m4_", "thermal_", "model_"),
    "learning": ("m5_", "learning_"),
    "planning": ("m6_", "plan", "anticipation", "energy"),
    "safety": ("m3_", "p0_", "actuat", "safety_", "virtual_", "fallback", "local_control"),
    "compute": ("m7_", "benchmark_compute", "pilot_report", "stage_compute", "release_bundle"),
    "ha": ("m1_", "ha_", "profiles", "configuration", "config_flow", "simulation", "sensor",
           "entity", "button", "binary_sensor", "select", "switch", "diagnostics", "runtime", "targets", "const", "__init__"),
    "contract": ("requirements_docs", "test_selection"),
}
BOUNDARIES = {
    "freshness": {"recorder", "observe", "shadow", "ha"},
    "recorder": {"freshness", "storage", "observe", "forecast", "shadow", "ha"},
    "ventilation": {"shadow", "forecast", "planning"},
    "shadow": {"freshness", "recorder", "ventilation", "forecast", "ha"},
    "forecast": {"ventilation", "physics", "shadow", "recorder", "ha"},
    "physics": {"forecast", "learning", "planning"},
    "frontend": {"ha"},
    "learning": {"physics", "planning", "ha"},
    "planning": {"learning", "safety", "ha"},
    "observe": {"freshness", "recorder", "storage", "ha"},
}

# Small independent witnesses. Their definitions and IDs are checked by contract tests.
WITNESSES = {
    "freshness": (627, 628, 629, 330, 637), "recorder": (382, 383, 377, 385, 387, 611, 619, 623, 624, 631, 645),
    "shadow": (582, 584, 585, 595, 603, 608, 537, 553),
    "ventilation": (410, 413, 595, 607, 608),
    "forecast": (505, 508, 520, 537), "physics": (170, 174, 505, 508),
    "safety": (470, 472, 474, 488, 494, 659, 660), "storage": (357, 485),
    "frontend": (24, 25), "planning": (269, 584, 585), "learning": (230,),
    "observe": (318, 319, 330, 627), "ha": (45, 46, 470),
    "compute": (293,), "contract": (436, 437),
}
SAFETY = (470, 472, 474)
STAGES = ("quick", "integration", "feature")
CRITICAL = {"safety", "storage"}
LIFECYCLE = {"__init__", "runtime", "configuration", "config_flow", "observe_live",
             "planning_state", "learning_registry", "model_archive", "const", "entity"}


def domain(path):
    if "/frontend/" in path or path == "scripts/test_selection/browser.mjs":
        return "frontend"
    if "/compute/" in path:
        return "compute"
    if path.startswith(("scripts/requirements_docs/", "scripts/test_selection/")):
        return "contract"
    stem = Path(path).stem.removeprefix("test_")
    return next((g for g, prefixes in GROUPS.items() if stem.startswith(prefixes)), None)


def classify(test):
    path = test["path"]
    group = domain(path) or "unknown"
    name = Path(path).stem
    if test["id"] in {"TEST-00377", "TEST-00631", "TEST-00637", "TEST-00645"}:
        stage, runtime = "quick", "python-sqlite"
    elif test["id"] in {"TEST-00643", "TEST-00644"}:
        stage, runtime = "integration", "ha"
    elif name == "e2e_heating_ha":
        stage, runtime = "integration", "ha-chromium"
    elif path.endswith((".mjs", ".js")):
        stage, runtime = "quick", "chromium"
    elif name in {"test_ha_integration", "test_ha_demo", "test_m1_ha", "test_shadow_diagnostics",
                  "test_m5_integration", "test_m7_compute"}:
        stage, runtime = "integration", "ha"
    elif name in {"test_observe_store", "test_recorder_history", "test_primary_storage", "test_p1_storage",
                  "test_room_thermal", "test_shadow", "test_observe_forecast_reads"}:
        stage, runtime = "integration", "python-sqlite"
    elif (name in {"test_m6_qualified", "test_m6_planner", "test_m5_evaluation",
                   "test_m5_service", "test_m4_trial"} or group == "unknown"):
        stage, runtime = "feature", "python"
    else:
        stage, runtime = "quick", "python"
    return dict(group=group, stage=stage, runtime=runtime)


# These checks bridge domains which share the HA bootstrap. The complete import
# closure (including unrelated HA fixtures) stays in feature, not in every dev run.
INTEGRATIONS = {
    "freshness": (69, 358, 379, 380, 381, 632, 635, 638, 639, 640),
    "shadow": (69, 358, 381, 407, 519, 638, 640),
    "ventilation": (74, 403, 408, 519, 525),
    "forecast": (74, 315, 316, 317, 358, 381, 523),
    "physics": (76, 407, 516, 517, 643, 644),
    "planning": (87, 92, 93, 285, 288, 643, 644),
    "recorder": (69, 70, 340, 351, 357, 358, 359, 526, 638, 640),
    "observe": (5, 8, 12, 69, 70, 351, 359, 381, 638),
    "frontend": (60, 61),
    "compute": (80, 93, 644),
    "learning": (4, 78, 79, 80, 286, 641, 643),
    "safety": (2, 14, 15, 16, 17, 69, 80, 81, 82, 83, 84, 85, 86, 87, 93, 643, 644),
    "storage": (10, 15, 16, 68, 69, 70, 79, 82, 86, 87, 315, 316, 317, 381),
}
