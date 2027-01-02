"""Optional observed wind. Only a single selected weather source is admissible."""

from math import isfinite

WIND = "@observed_wind_m_s"


def speed(state, attributes):
    if (state in (None, "unknown", "unavailable", "") or attributes.get("restored")
            or attributes.get("assumed_state") or attributes.get("optimistic")):
        return None
    value = attributes.get("wind_speed")
    unit = attributes.get("wind_speed_unit")
    if type(value) not in (int, float) or not isinstance(unit, str):
        return None
    factor = {"km/h": 1 / 3.6, "m/s": 1., "mph": .44704, "kn": 1852 / 3600}.get(unit)
    if factor and 0 <= value <= 1e6 and isfinite(value):
        return factor * value
    return None


def current(hass, scope, now):
    for target in scope.targets:
        if target.alias == WIND:
            state = hass.states.get(target.entity_id)
            if (state and target.identity_start <= state.last_updated <= now
                    and (now - state.last_updated).total_seconds() <= target.age):
                return state.last_updated, speed(state.state, state.attributes), target.age
    return None
