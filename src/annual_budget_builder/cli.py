"""Command line: run the example budget and print the summary.

Usage:
    python -m annual_budget_builder.cli --example
    python -m annual_budget_builder.cli --csv examples/sample_budget_inputs.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import sys

from .budget import MONTHS, build_budget, check_budget
from .commentary import draft_budget_commentary


def _example_lines() -> list[dict]:
    return [
        {"line": "Subscription revenue", "kind": "revenue",
         "prior_annual": 1200000, "growth_pct": 25, "seasonality": "back_loaded"},
        {"line": "Services revenue", "kind": "revenue",
         "prior_annual": 300000, "growth_pct": 10, "seasonality": "even"},
        {"line": "Payroll", "kind": "expense",
         "prior_annual": 900000, "growth_pct": 15, "seasonality": "even"},
        {"line": "Software", "kind": "expense",
         "prior_annual": 120000, "growth_pct": 20, "seasonality": "even"},
        {"line": "Marketing", "kind": "expense",
         "prior_annual": 180000, "growth_pct": 0, "seasonality": "front_loaded"},
        {"line": "Rent", "kind": "expense",
         "prior_annual": 96000, "growth_pct": 3, "seasonality": "even"},
    ]


def _print_budget(budget: dict) -> None:
    print("Annual budget")
    for line in budget["lines"]:
        print(f"  {line['line']} ({line['kind']}): "
              f"${line['prior_annual']:,.0f} -> ${line['annual']:,.0f} "
              f"({line['growth_pct']:+.0f}%, {line['seasonality']})")
    print(f"\nRevenue:  ${budget['revenue']['annual']:,.0f} "
          f"(quarters: {', '.join(f'${q:,.0f}' for q in budget['revenue']['quarters'])})")
    print(f"Expenses: ${budget['expenses']['annual']:,.0f} "
          f"(quarters: {', '.join(f'${q:,.0f}' for q in budget['expenses']['quarters'])})")
    print(f"Net:      ${budget['net']['annual']:,.0f}")
    print("Monthly net: " + ", ".join(
        f"{m}=${v:,.0f}" for m, v in zip(MONTHS, budget["net"]["months"]))) 
    print("\nChecks")
    print(json.dumps(check_budget(budget), indent=2))
    print("\n" + draft_budget_commentary(budget))


def _example() -> None:
    _print_budget(build_budget(_example_lines()))


def _from_csv(path: str) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    lines = [{
        "line": r["line"],
        "kind": r.get("kind", "expense"),
        "prior_annual": float(r["prior_annual"]),
        "growth_pct": float(r.get("growth_pct", 0)),
        "seasonality": r.get("seasonality") or "even",
    } for r in rows]
    _print_budget(build_budget(lines))


def main(argv=None):
    p = argparse.ArgumentParser(description="Annual Budget Builder")
    p.add_argument("--example", action="store_true", help="Run the built-in example")
    p.add_argument("--csv", help="Path to a budget-inputs CSV "
                   "(line,prior_annual,growth_pct,kind,seasonality)")
    args = p.parse_args(argv)
    if args.example:
        _example()
        return 0
    if args.csv:
        _from_csv(args.csv)
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
