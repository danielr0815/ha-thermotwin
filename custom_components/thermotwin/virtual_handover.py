"""Commissioning evidence for the built-in virtual plant only."""

from .actuation import Sequencer
from .actuation_adapter import PUMP, valve_endpoint


def verify_bindings(sequence, groups):
    """Match the actual registered channels and individual qualification results."""
    expected = {PUMP: {"pump_off", "pump_on", "pump_stop"}}
    for group in groups:
        expected[valve_endpoint(group)] = {"valve_logical_0", "valve_logical_100", "valve_profile"}
    status = sequence.snapshot()
    report = status["qualification"]
    if (len(expected) < 2 or set(sequence.adapter.channels) != expected.keys()
            or status["operating_state"] != "READY" or not sequence.confirmed_off
            or not report or report["scope"] != "virtual" or report["all_passed"] is not True):
        raise ValueError("Virtual takeover requires a qualified, stationary READY plant")
    mandatory = {
        "hydraulic_path", "pump_shutdown_behavior", "period_minimum_times",
        "safety_profile", "rest_pwm_excluded", "legacy_controller_inactive",
        "mode_endpoint_qualified", "watchdog",
    }
    found = {name: set() for name in expected}
    for check in report["checks"]:
        if check["passed"] is not True:
            raise ValueError("Failed virtual commissioning check")
        if "endpoint" in check:
            endpoint = check["endpoint"]
            if endpoint not in found or check["id"] in found[endpoint]:
                raise ValueError("Unexpected or duplicate virtual binding")
            found[endpoint].add(check["id"])
        elif check["id"] in mandatory:
            mandatory.remove(check["id"])
        else:
            raise ValueError("Unexpected or duplicate virtual safety check")
    if mandatory or expected != found:
        raise ValueError("Incomplete virtual pump group")
    return sorted(expected)


def outage_trial(sequence):
    """Exercise a separate synthetic circuit before enabling the commissioned one."""
    probe = Sequencer(sequence.profile, sequence.group_profiles, instance_id="virtual-outage-probe")
    if not probe.qualify(0)["all_passed"]:
        raise ValueError("Unqualified outage probe")
    demand = dict.fromkeys(probe.group_profiles, True)
    for second in range(probe.profile.period_s):
        probe.step(second, demand, demand)
        if probe.pump_on:
            break
    if not probe.pump_on or not probe.profile.watchdog_timeout_s:
        raise ValueError("No running virtual pump for outage test")
    deadline = probe.now + probe.profile.watchdog_timeout_s
    if not probe.simulate_controller_outage(deadline) or not probe.confirmed_off or probe.pump_on:
        raise ValueError("Virtual outage test failed")
    return {"running_at_s": second, "off_confirmed_at_s": deadline}


def prepare_handover(control, groups):
    """Do not accept caller-supplied qualification or a site report as authority."""
    if control.causes:
        raise ValueError("Virtual safety prerequisites missing")
    return {
        "scope": "virtual", "site_takeover_authorized": False,
        "endpoints": verify_bindings(control.sequence, groups),
        "outage": outage_trial(control.sequence),
    }
