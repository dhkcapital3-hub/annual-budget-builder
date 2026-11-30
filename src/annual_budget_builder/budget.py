"""Build an annual budget from prior-year actuals and growth rates.

Each budget line is a dict with:
    line: str            — e.g. "Subscription revenue"
    kind: "revenue" | "expense"
    prior_annual: float  — last year's actual annual total
    growth_pct: float    — expected change vs last year, in percent
    seasonality: str     — a named profile from phasing.py (default "even")

The builder returns, per line, the new annual total, the 12 monthly
amounts and the 4 quarterly totals, plus company totals for revenue,
expenses and net, month by month, quarter by quarter and for the year.
"""

from __future__ import annotations

from .phasing import phase_annual

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def grow_line(prior_annual: float, growth_pct: float) -> float:
    """Apply a growth rate (percent) to a prior-year annual total."""
    return round(prior_annual * (1 + growth_pct / 100), 2)


def quarterly_totals(months: list[float]) -> list[float]:
    """Sum 12 monthly amounts into 4 quarterly totals."""
    if len(months) != 12:
        raise ValueError(f"Expected 12 monthly amounts, got {len(months)}")
    return [round(sum(months[i:i + 3]), 2) for i in (0, 3, 6, 9)]


def build_budget(lines: list[dict]) -> dict:
    """Build the full annual budget from a list of budget lines."""
    built_lines = []
    for line in lines:
        kind = line.get("kind", "expense")
        if kind not in ("revenue", "expense"):
            raise ValueError(f"Line {line.get('line')!r}: kind must be "
                             f"'revenue' or 'expense', got {kind!r}")
        prior = float(line["prior_annual"])
        annual = grow_line(prior, float(line.get("growth_pct", 0)))
        months = phase_annual(annual, profile=line.get("seasonality", "even"))
        built_lines.append({
            "line": line["line"],
            "kind": kind,
            "prior_annual": round(prior, 2),
            "growth_pct": float(line.get("growth_pct", 0)),
            "seasonality": line.get("seasonality", "even"),
            "annual": annual,
            "months": months,
            "quarters": quarterly_totals(months),
        })

    def _totals(kind: str) -> dict:
        kind_lines = [l for l in built_lines if l["kind"] == kind]
        months = [round(sum(l["months"][i] for l in kind_lines), 2) for i in range(12)]
        annual = round(sum(l["annual"] for l in kind_lines), 2)
        return {"annual": annual, "months": months,
                "quarters": quarterly_totals(months)}

    revenue = _totals("revenue")
    expenses = _totals("expense")
    net_months = [round(revenue["months"][i] - expenses["months"][i], 2)
                  for i in range(12)]
    net = {"annual": round(revenue["annual"] - expenses["annual"], 2),
           "months": net_months, "quarters": quarterly_totals(net_months)}
    prior_revenue = round(sum(l["prior_annual"] for l in built_lines
                              if l["kind"] == "revenue"), 2)
    prior_expenses = round(sum(l["prior_annual"] for l in built_lines
                               if l["kind"] == "expense"), 2)

    return {
        "lines": built_lines,
        "revenue": revenue,
        "expenses": expenses,
        "net": net,
        "prior_revenue_annual": prior_revenue,
        "prior_expenses_annual": prior_expenses,
        "prior_net_annual": round(prior_revenue - prior_expenses, 2),
    }


def check_budget(budget: dict) -> dict:
    """Check a built budget for the things a CFO would flag first.

    Returns plain facts only — no invented causes. A warning is raised
    when a month's net is negative, when expenses are 90% or more of
    revenue for the year, or when the annual net is negative.
    """
    revenue = budget["revenue"]["annual"]
    expenses = budget["expenses"]["annual"]
    net = budget["net"]["annual"]
    warnings = []
    if net < 0:
        warnings.append(f"Annual net is negative: ${net:,.0f}.")
    if revenue > 0 and expenses / revenue >= 0.9:
        warnings.append(
            f"Expenses are {expenses / revenue:.0%} of revenue for the year.")
    negative_months = [MONTHS[i] for i, m in enumerate(budget["net"]["months"])
                       if m < 0]
    if negative_months:
        warnings.append(
            "Net is negative in: " + ", ".join(negative_months) + ".")
    expense_lines = sorted(
        (l for l in budget["lines"] if l["kind"] == "expense"),
        key=lambda l: l["annual"], reverse=True)
    largest = expense_lines[0]["line"] if expense_lines else None
    return {
        "annual_revenue": revenue,
        "annual_expenses": expenses,
        "annual_net": net,
        "net_margin_pct": round(net / revenue * 100, 1) if revenue else None,
        "expense_share_of_revenue_pct": round(expenses / revenue * 100, 1)
        if revenue else None,
        "largest_expense_line": largest,
        "negative_net_months": negative_months,
        "warnings": warnings,
    }
