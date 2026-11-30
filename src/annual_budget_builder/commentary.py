"""Deterministic draft commentary for a built budget.

The text only repeats numbers the builder actually produced. It never
invents a cause for a change, and it is always marked for human review
before it goes to a board or investor.
"""

from __future__ import annotations

from .budget import check_budget


def draft_budget_commentary(budget: dict) -> str:
    """Write a first-draft, one-paragraph summary of the annual budget."""
    check = check_budget(budget)
    revenue = check["annual_revenue"]
    expenses = check["annual_expenses"]
    net = check["annual_net"]
    prior_net = budget["prior_net_annual"]
    change = net - prior_net
    direction = "up" if change >= 0 else "down"
    lines = [
        f"Draft budget: ${revenue:,.0f} revenue and ${expenses:,.0f} "
        f"expenses for the year, for a net of ${net:,.0f} "
        f"({check['net_margin_pct']}% margin).",
        f"Net is {direction} ${abs(change):,.0f} vs last year's "
        f"${prior_net:,.0f}.",
    ]
    if check["largest_expense_line"]:
        lines.append(
            f"Largest expense line: {check['largest_expense_line']}.")
    if check["warnings"]:
        lines.append("Flags: " + " ".join(check["warnings"]))
    lines.append("Human review required before sharing — "
                 "check every growth rate and seasonality profile.")
    return " ".join(lines)
