# Annual Budget Builder

Small, auditable annual budgets for startups and fractional CFOs.

No API keys. No network calls. No black box. Every number can be
traced back to its inputs, and every draft summary is marked
for human review before it goes to a board or investor.

Built by Diana Kwon.

## What it does

- **Growth per line** — apply a growth rate to each line's prior-year
  annual total, revenue and expenses separately.
- **Seasonality phasing** — split each annual total across 12 months
  with a named profile: `even`, `front_loaded`, `back_loaded`,
  `q4_heavy`, or `summer_peak`. The 12 months always add up to the
  annual total exactly, to the cent.
- **Quarterly and annual totals** — revenue, expenses, and net, month
  by month, quarter by quarter, and for the year.
- **Budget checks** — net margin, expenses as a share of revenue,
  largest expense line, and the months where net goes negative.
  Plain facts only, no invented causes.
- **Draft budget summary** — deterministic first-draft text with the
  exact numbers filled in. It never invents a cause.

## Quick start

```bash
python -m annual_budget_builder.cli --example
```

Or with your own CSV (`line,prior_annual,growth_pct,kind,seasonality`):

```bash
python -m annual_budget_builder.cli --csv examples/sample_budget_inputs.csv
```

In Python:

```python
from annual_budget_builder import build_budget, draft_budget_commentary

budget = build_budget([
    {"line": "Subscription revenue", "kind": "revenue",
     "prior_annual": 1200000, "growth_pct": 25, "seasonality": "back_loaded"},
    {"line": "Payroll", "kind": "expense",
     "prior_annual": 900000, "growth_pct": 15, "seasonality": "even"},
])
print(budget["revenue"]["annual"])  # 1500000.0
print(budget["net"]["annual"])
print(draft_budget_commentary(budget))
```

## Tests

```bash
python -m pytest tests -q
```

## Status

v0.1.0 — early, focused, and intentionally small. The next steps
are real-world use: try it on a real year, file issues for the
lines, growth rates, and seasonality your budget actually needs,
and tell us what the pack is missing.

## License

MIT — see `LICENSE`.
