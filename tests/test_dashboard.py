from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dashboard.calculations import break_even_extra_revenue, calculate_npv  # noqa: E402


def test_approved_v2b_npv_reproduces_source() -> None:
    row = pd.read_csv(ROOT / "data" / "economic_results_SYNTHETIC.csv").query(
        "scenario == 'V2B' and band == 'base'"
    ).iloc[0]
    actual = calculate_npv(
        capex=float(row.capex_krw),
        annual_cash=float(row.annual_cash_krw),
        discount_rate=float(row.discount_rate),
        years=10,
        residual_value=float(row.residual_value_krw),
        replacement_cost=float(row.replacement_cost_krw),
        replacement_year=int(row.hardware_replacement_year),
    )
    assert round(actual) == int(row.npv_10yr_krw) == -62_908_380


def test_break_even_extra_revenue_reaches_zero_npv() -> None:
    extra = break_even_extra_revenue(51_000_000, -1_712_483, 0.045, 10, 2_550_000)
    npv = calculate_npv(51_000_000, -1_712_483 + extra, 0.045, 10, 2_550_000)
    assert abs(npv) < 1e-6


def test_approved_headline_values() -> None:
    scenario = pd.read_csv(ROOT / "data" / "scenario_summary_SYNTHETIC.csv").set_index("scenario")
    assert scenario.loc["BASE", "baseline_peak_kw"] == 409.132612
    assert scenario.loc["V2B", "peak_reduction_kw"] == 0.0
    assert scenario.loc["FIXED_ESS_50", "peak_reduction_kw"] == 50.0
    assert int(scenario["is_dummy"].sum()) == len(scenario)

