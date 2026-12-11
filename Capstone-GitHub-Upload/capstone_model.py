"""Connect the Project 1 DCF to the saved Project 2 ETF allocations."""

import json
from math import isfinite

from scipy.optimize import brentq

from exposure_baseline import ROOT, read_input
from proforma import YEARS, project
from workbench import (
    BASE_TERMINAL_GROWTH, BASE_WACC, scenario_assumptions, validation_checks, value_forecast_fcff,
)


DRIVERS = {"revenue_growth": "Revenue growth", "gross_margin": "Gross margin"}
ISSUERS = ("Microsoft", "Alphabet", "NVIDIA", "Apple")
MARKET_FILE = "corporate/market-price-reference.json"
EXPOSURE_FILE = "holdings/four-company-exposure.json"
OPTIMIZER_FILES = {"6%": "project-2-floor-06.json", "9%": "project-2-floor-09.json"}


def forecast(assumptions):
    for growth in assumptions["revenue_growth"]:
        if not isfinite(growth) or growth <= -1:
            raise ValueError("Annual revenue growth must be finite and above −100%.")
    for margin in assumptions["gross_margin"]:
        if not isfinite(margin) or not 0 < margin < 1:
            raise ValueError("Gross margin must be between 0% and 100%.")
    return project(assumptions)


def valuate(driver=None, fiscal_year=None, updated_value=None):
    assumptions = scenario_assumptions()
    if driver is not None:
        if driver not in DRIVERS or fiscal_year not in YEARS or updated_value is None:
            raise ValueError("Select an operating driver and a forecast fiscal year.")
        assumptions[driver][YEARS.index(fiscal_year)] = updated_value
    return valuate_assumptions(assumptions)


def valuate_assumptions(assumptions):
    rows = forecast(assumptions)
    valuation = value_forecast_fcff(rows, assumptions)
    checks = validation_checks(rows, assumptions, BASE_WACC, BASE_TERMINAL_GROWTH)
    failures = [name for name, (passed, _) in checks.items() if not passed]
    if failures:
        raise ValueError("Valuation withheld. Failed checks: " + ", ".join(failures))
    return {
        "value_per_diluted_share_usd": valuation.value_per_share,
        "cash_capex_usd_millions": assumptions["cash_capex"],
        "finance_lease_additions_usd_millions": assumptions["finance_lease_additions"],
        "forecast": [
            {"fiscal_year": year, "revenue_growth": growth, "gross_margin": margin,
             "revenue_usd_millions": row.revenue, "fcff_usd_millions": fcff}
            for year, growth, margin, row, fcff in zip(
                YEARS, assumptions["revenue_growth"], assumptions["gross_margin"], rows, valuation.fcff
            )
        ],
        "checks": {name: {"passed": passed, "detail": detail} for name, (passed, detail) in checks.items()},
    }


def market_implied_growth(market_price, base_value):
    """Solve for a parallel upward shift to Project 1's five annual growth inputs."""
    if market_price <= base_value:
        return None

    def difference(shift):
        assumptions = scenario_assumptions(revenue_growth_shift=shift)
        return value_forecast_fcff(forecast(assumptions), assumptions).value_per_share - market_price

    maximum_shift = 0.50
    if difference(maximum_shift) < 0:
        return None
    shift = brentq(difference, 0.0, maximum_shift)
    assumptions = scenario_assumptions(revenue_growth_shift=shift)
    forecast_rows = forecast(assumptions)
    valuation = value_forecast_fcff(forecast_rows, assumptions)
    return {
        "parallel_annual_growth_shift": shift,
        "growth_by_fiscal_year": dict(zip(YEARS, assumptions["revenue_growth"])),
        "implied_value_per_share": valuation.value_per_share,
        "validation_passed": all(
            passed for passed, _ in validation_checks(
                forecast_rows, assumptions, BASE_WACC, BASE_TERMINAL_GROWTH
            ).values()
        ),
    }


def stress_allocation(weights, funds, shock):
    totals = dict.fromkeys(ISSUERS, 0.0)
    if abs(sum(weights.values()) - 1) > 1e-9:
        raise ValueError("ETF allocation must sum to 100%.")
    for ticker, allocation in weights.items():
        if not isfinite(allocation) or allocation < 0:
            raise ValueError(f"Invalid portfolio allocation for {ticker}.")
        if not allocation:
            continue
        holdings = funds.get(ticker, {}).get("weights_by_issuer", {})
        for issuer in ISSUERS:
            weight = holdings.get(issuer)
            if weight is None or not isfinite(weight) or not 0 <= weight <= 1:
                raise ValueError(f"Holdings evidence missing or invalid for {ticker} / {issuer}.")
            totals[issuer] += allocation * weight
    four_company_weight = sum(totals.values())
    return {
        "weights_by_issuer": totals,
        "four_company_weight": four_company_weight,
        "market_holds_impact": 0.0,
        "microsoft_only_impact": totals["Microsoft"] * shock,
        "four_company_impact": four_company_weight * shock,
    }


def stress_portfolios(exposure, market_price, dcf_value):
    if not all(isfinite(value) for value in (market_price, dcf_value)) or market_price <= 0 or dcf_value <= 0:
        raise ValueError("Both per-share values must be positive and finite.")
    scenarios = []
    shock = dcf_value / market_price - 1.0
    for floor in OPTIMIZER_FILES:
        if floor not in exposure["portfolio_exposures"]:
            raise ValueError(f"Missing saved {floor} allocation for the concentration comparison.")
        portfolio = exposure["portfolio_exposures"][floor]
        impact = stress_allocation(portfolio["etf_weights"], exposure["funds"], shock)
        optimizer_run = read_input(OPTIMIZER_FILES[floor])
        optimizer_result = optimizer_run["result"]
        if optimizer_result["weights"] != portfolio["etf_weights"]:
            raise ValueError(f"Holdings analysis does not match the saved {floor} optimizer weights.")
        estimated_return = optimizer_result["expected_return"]
        return_floor = optimizer_run["mandate"]["minimum_return"]
        adjusted_return = estimated_return + impact["four_company_impact"]
        scenarios.append({
            "return_floor": floor,
            "etf_weights": portfolio["etf_weights"],
            **impact,
            "base_estimated_annual_return": estimated_return,
            "base_estimated_annual_volatility": optimizer_result["volatility"],
            "illustrative_annual_return_after_four_company_shock": adjusted_return,
            "illustrative_return_passes_standing_floor": adjusted_return >= 0.06,
            "illustrative_return_passes_selection_floor": adjusted_return >= return_floor,
        })
    standing, experimental = scenarios
    # Signed differences in decimal units, using the unrounded portfolios.
    comparison = {
        key: experimental[key] - standing[key]
        for key in (
            "base_estimated_annual_return", "four_company_weight", "market_holds_impact",
            "microsoft_only_impact", "four_company_impact",
        )
    }
    return {"microsoft_price_shock": shock, "portfolios": scenarios, "nine_minus_six": comparison}


def baseline():
    market = read_input(MARKET_FILE)
    exposure = read_input(EXPOSURE_FILE)
    dcf = valuate()
    price = market["regular_session_close"]
    return {
        "market_reference": market,
        "allocation_decision_as_of": exposure["allocation_decision_as_of"],
        "holdings_comparison_as_of": exposure["comparison_as_of"],
        "valuation": dcf,
        "market_implied_growth": market_implied_growth(price, dcf["value_per_diluted_share_usd"]),
        "stress": stress_portfolios(exposure, price, dcf["value_per_diluted_share_usd"]),
    }


if __name__ == "__main__":
    path = ROOT / "output" / "app-baseline.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(baseline(), indent=2) + "\n", encoding="utf-8")
    print(path.relative_to(ROOT))
