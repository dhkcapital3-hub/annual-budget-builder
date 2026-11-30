"""Annual Budget Builder — small, auditable annual budgets for startups.

Turn last year's actuals into next year's monthly budget: apply a
growth rate per line, phase the annual total across the year with a
named seasonality profile, and get quarterly and annual totals that
add up exactly. Built for fractional CFOs and founders who need a
budget they can defend line by line.

No API keys, no network calls, no black box. Every number can be
traced back to its inputs, and every draft summary is marked for
human review before it goes to a board or investor.
"""

from .budget import build_budget, check_budget, grow_line, quarterly_totals
from .commentary import draft_budget_commentary
from .phasing import SEASONALITY_PROFILES, phase_annual, seasonality_weights

__all__ = [
    "SEASONALITY_PROFILES",
    "build_budget",
    "check_budget",
    "draft_budget_commentary",
    "grow_line",
    "phase_annual",
    "quarterly_totals",
    "seasonality_weights",
]

__version__ = "0.1.0"
