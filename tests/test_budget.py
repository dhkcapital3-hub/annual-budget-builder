"""Tests for annual-budget-builder v0.1.0."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from annual_budget_builder import (
    build_budget,
    check_budget,
    draft_budget_commentary,
    grow_line,
    phase_annual,
    quarterly_totals,
    seasonality_weights,
)
from annual_budget_builder.cli import _example_lines, main


def test_phase_even_splits_evenly_and_sums_exactly():
    months = phase_annual(120000, profile="even")
    assert months == [10000.0] * 12
    assert round(sum(months), 2) == 120000


def test_phase_back_loaded_is_back_loaded_and_sums_exactly():
    months = phase_annual(1500000, profile="back_loaded")
    assert months[0] == 90000.0
    assert months[-1] == 180000.0
    assert months[-1] > months[0]
    assert round(sum(months), 2) == 1500000


def test_phase_rejects_weights_that_do_not_sum_to_one():
    try:
        phase_annual(120000, weights=[0.1] * 12)
    except ValueError as e:
        assert "sum to 1" in str(e)
    else:
        raise AssertionError("Expected ValueError for weights summing to 1.2")


def test_phase_rejects_unknown_profile():
    try:
        seasonality_weights("mystery")
    except ValueError as e:
        assert "Unknown seasonality profile" in str(e)
    else:
        raise AssertionError("Expected ValueError for unknown profile")


def test_grow_line_applies_positive_and_negative_growth():
    assert grow_line(1200000, 25) == 1500000.0
    assert grow_line(180000, -10) == 162000.0


def test_build_budget_example_totals():
    budget = build_budget(_example_lines())
    assert budget["revenue"]["annual"] == 1830000.0
    assert budget["expenses"]["annual"] == 1457880.0
    assert budget["net"]["annual"] == 372120.0
    assert budget["prior_net_annual"] == 204000.0


def test_quarterly_totals_add_up_and_q1_revenue_is_right():
    budget = build_budget(_example_lines())
    assert round(sum(budget["revenue"]["quarters"]), 2) == 1830000.0
    assert budget["revenue"]["quarters"][0] == 367500.0
    assert quarterly_totals([10000.0] * 12) == [30000.0] * 4


def test_check_budget_flags_the_two_negative_months():
    budget = build_budget(_example_lines())
    check = check_budget(budget)
    assert check["net_margin_pct"] == 20.3
    assert check["largest_expense_line"] == "Payroll"
    assert check["negative_net_months"] == ["Jan", "Feb"]
    assert any("Jan" in w for w in check["warnings"])


def test_commentary_repeats_real_numbers_and_requires_human_review():
    budget = build_budget(_example_lines())
    text = draft_budget_commentary(budget)
    assert "$1,830,000" in text
    assert "$372,120" in text
    assert "Human review required" in text


def test_cli_example_runs():
    assert main(["--example"]) == 0
