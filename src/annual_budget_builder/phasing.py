"""Phase an annual total into 12 monthly amounts.

Seasonality weights must add up to 1. The monthly amounts are rounded
to cents, and the last month absorbs the rounding difference, so the
12 months always add up to the annual total exactly (to the cent).
"""

from __future__ import annotations

SEASONALITY_PROFILES: dict[str, list[float]] = {
    # Flat across the year.
    "even": [1 / 12] * 12,
    # Heavier in the first half of the year.
    "front_loaded": [0.12, 0.11, 0.10, 0.09, 0.09, 0.08,
                     0.08, 0.07, 0.07, 0.07, 0.06, 0.06],
    # Heavier in the second half of the year.
    "back_loaded": [0.06, 0.06, 0.07, 0.07, 0.07, 0.08,
                    0.08, 0.09, 0.09, 0.10, 0.11, 0.12],
    # Q4 is the biggest quarter.
    "q4_heavy": [0.07, 0.07, 0.08, 0.08, 0.08, 0.08,
                 0.08, 0.08, 0.08, 0.09, 0.10, 0.11],
    # June to August is the peak.
    "summer_peak": [0.07, 0.07, 0.08, 0.08, 0.09, 0.11,
                    0.11, 0.10, 0.08, 0.07, 0.07, 0.07],
}


def seasonality_weights(profile: str) -> list[float]:
    """Return the 12 monthly weights for a named seasonality profile."""
    try:
        return list(SEASONALITY_PROFILES[profile])
    except KeyError:
        known = ", ".join(sorted(SEASONALITY_PROFILES))
        raise ValueError(f"Unknown seasonality profile {profile!r}. Known: {known}") from None


def phase_annual(annual: float, weights: list[float] | None = None,
                 profile: str = "even") -> list[float]:
    """Split an annual total into 12 monthly amounts.

    Pass either a list of 12 weights or a named profile. Weights must
    sum to 1 (within a small tolerance) and must not be negative.
    The returned months sum to ``annual`` exactly, to the cent.
    """
    if weights is None:
        weights = seasonality_weights(profile)
    if len(weights) != 12:
        raise ValueError(f"Expected 12 monthly weights, got {len(weights)}")
    if any(w < 0 for w in weights):
        raise ValueError("Seasonality weights must not be negative")
    if abs(sum(weights) - 1.0) > 1e-9:
        raise ValueError(f"Seasonality weights must sum to 1, got {sum(weights):.6f}")

    months = [round(annual * w, 2) for w in weights[:11]]
    months.append(round(annual - sum(months), 2))
    return months
