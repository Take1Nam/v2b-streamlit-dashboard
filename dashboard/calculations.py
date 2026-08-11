from __future__ import annotations


def annuity_factor(rate: float, years: int) -> float:
    if years <= 0:
        raise ValueError("years must be positive")
    if rate == 0:
        return float(years)
    return (1 - (1 + rate) ** -years) / rate


def calculate_npv(
    capex: float,
    annual_cash: float,
    discount_rate: float,
    years: int,
    residual_value: float = 0,
    replacement_cost: float = 0,
    replacement_year: int | None = None,
) -> float:
    value = -capex + annual_cash * annuity_factor(discount_rate, years)
    value += residual_value / ((1 + discount_rate) ** years)
    if replacement_cost and replacement_year and replacement_year <= years:
        value -= replacement_cost / ((1 + discount_rate) ** replacement_year)
    return value


def break_even_extra_revenue(
    capex: float,
    current_annual_cash: float,
    discount_rate: float,
    years: int,
    residual_value: float = 0,
    replacement_cost: float = 0,
    replacement_year: int | None = None,
) -> float:
    present_cost = capex - residual_value / ((1 + discount_rate) ** years)
    if replacement_cost and replacement_year and replacement_year <= years:
        present_cost += replacement_cost / ((1 + discount_rate) ** replacement_year)
    required_annual_cash = present_cost / annuity_factor(discount_rate, years)
    return max(0.0, required_annual_cash - current_annual_cash)


def simple_payback(capex: float, annual_cash: float) -> float | None:
    if annual_cash <= 0:
        return None
    return capex / annual_cash

