"""One fixed heat balance for every opening, including incomplete equipment.

For each effective thermal mode, C*dD/dt = Gv*(contrast-D) - Gr*D.
D is the temperature deficit relative to undisturbed equilibrium. Only
conductance/capacity ratios per minute are identifiable from temperature.
"""

from math import exp, expm1, log, isfinite
from .room_air_recovery import Recovery


def advance(deficit, contrast, minutes, conductance, half):
    """Exact solution at constant boundary temperatures and Gv/C, Gr/C."""
    rate = conductance + log(2.) / half
    return deficit + (contrast * conductance / rate - deficit) * -expm1(-rate * minutes)


def project(modes, prior, contrast, conductance, minutes, closed_minutes=0.):
    """Both modes always exist. Equal half-lives represent unresolved storage."""
    if not all(isfinite(x) and x >= 0 for x in (prior, contrast, conductance, minutes, closed_minutes)):
        raise ValueError("Invalid thermal input")
    def channel(half):
        deficit = advance(prior, contrast, minutes, conductance, half)
        return advance(deficit, contrast, closed_minutes, 0., half)
    return modes.fast_share * channel(modes.fast_min) + (1 - modes.fast_share) * channel(modes.slow_min)


def identify(modes, fraction, minutes):
    """Invert the same balance for an observed fractional loss, starting at rest."""
    if not isfinite(fraction) or not isfinite(minutes) or minutes <= 0:
        raise ValueError("Invalid calibration interval")
    if fraction <= 0:
        return 0.
    lo, hi = 0., 1.
    for _ in range(32):
        mid = (lo + hi) / 2
        if project(modes, 0., 1., mid, minutes) < fraction:
            lo = mid
        else:
            hi = mid
    return hi


def full_probability(age_minutes):
    """Prior given survival, not a sensor reading."""
    if type(age_minutes) not in (int, float) or not isfinite(age_minutes) or age_minutes < 0:
        raise ValueError("Invalid opening age")
    return .9 * exp(-age_minutes / 15)


def opening(age, predicted_fraction, observed_fraction=None, gas_ratio=None):
    """Relative opening, not an angle. Use current evidence, never future duration."""
    p = full_probability(age)
    # A full aperture is the short-opening prior. Long survival makes a
    # restriction more likely. Evidence may contradict either assumption.
    evidence = []
    if observed_fraction is not None and predicted_fraction > 0:
        evidence.append(observed_fraction / predicted_fraction)
    if gas_ratio is not None:
        evidence.append(gas_ratio)
    if evidence:
        weight = age / (age + 5.)
        p = (1 - weight) * p + weight * max(0., min(1., sum(evidence) / len(evidence)))
    return .1 + .9 * p


def uniform(half):
    return Recovery(half, half, .5)


def integrated_contrast(modes, prior, contrast, conductance, minutes):
    """Integral of the actual air/outdoor difference in K·min for the open leg."""
    def channel(half):
        rate = conductance + log(2.) / half
        steady = contrast * conductance / rate
        return (contrast - steady) * minutes + (prior - steady) * expm1(-rate * minutes) / rate
    return max(0., modes.fast_share * channel(modes.fast_min) + (1 - modes.fast_share) * channel(modes.slow_min))


def capacity_ratio(events, modes):
    """Effective capacity in units of air heat capacity, from paired CO2 and temperature."""
    from statistics import median

    values = []
    for e in events:
        if not (e.exchange and e.contrast_k and e.contrast_k >= 3 and e.drop_k
                and 0 < e.drop_k < e.contrast_k and e.duration > 0):
            continue
        exchange = identify(modes, e.drop_k / e.contrast_k, e.duration)
        ratio = e.exchange / (exchange * e.duration)
        if ratio >= 1 and exchange < 1:
            values.append(ratio)
    return median(values) if len(values) >= 3 else None
