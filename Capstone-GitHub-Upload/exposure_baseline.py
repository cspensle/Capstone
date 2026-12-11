"""Reproduce the Microsoft common-stock stress on two saved allocations."""

import json
from hashlib import sha256
from math import isclose
from pathlib import Path


ROOT = Path(__file__).resolve().parent
STOCK_RETURN_SHOCK = -0.30
RUN_FILES = ("project-2-floor-06.json", "project-2-floor-09.json")


def read_input(filename):
    return json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))


def evaluate(run, fund_holdings, stock_return_shock=STOCK_RETURN_SHOCK):
    result = run["result"]
    weights = result["weights"]
    if result["status"] != "optimal" or not isclose(sum(weights.values()), 1.0):
        raise ValueError("Expected a fully invested, successfully optimized allocation.")

    contributions = {}
    for fund, allocation in weights.items():
        if allocation == 0:
            contributions[fund] = 0.0
            continue
        if fund not in fund_holdings:
            raise ValueError(f"Missing Microsoft holdings input for allocated fund {fund}.")
        contributions[fund] = allocation * fund_holdings[fund]["weight"]

    exposure = sum(contributions.values())
    return {
        "minimum_estimated_annual_return": run["mandate"]["minimum_return"],
        "estimated_annual_return": result["expected_return"],
        "annualized_volatility": result["volatility"],
        "fund_weights": weights,
        "microsoft_exposure_by_fund": contributions,
        "microsoft_exposure": exposure,
        "portfolio_return_impact": exposure * stock_return_shock,
    }


def main():
    holdings = read_input("microsoft-equity-weights.json")
    base, higher_floor = [read_input(filename) for filename in RUN_FILES]
    price_hash = sha256((ROOT / "data/market/prices.csv").read_bytes()).hexdigest()
    if not (
        price_hash
        == base["prices_sha256"]
        == higher_floor["market_data"]["sha256"]
        == read_input("market/metadata.json")["prices_sha256"]
    ):
        raise ValueError("Bundled price snapshot does not match the saved optimizer inputs.")

    model_shock = read_input("microsoft-valuation-cases.json")["relative_dcf_value_change"]
    runs = [evaluate(run, holdings["funds"]) for run in (base, higher_floor)]
    output = {
        "portfolio_decision_date": "2026-11-23",
        "holdings_reference_date": holdings["holdings_reference_date"],
        "verified_prices_sha256": price_hash,
        "microsoft_return_shock": STOCK_RETURN_SHOCK,
        "assumption": "Illustrative Microsoft common-stock shock. All other security prices are held flat.",
        "holdings_evidence": holdings["funds"],
        "runs": runs,
        "incremental_portfolio_return_impact": (
            runs[1]["portfolio_return_impact"] - runs[0]["portfolio_return_impact"]
        ),
        "valuation_scenario": {
            "source": "data/microsoft-valuation-cases.json",
            "microsoft_return_shock": model_shock,
            "runs": [
                evaluate(run, holdings["funds"], model_shock)
                for run in (base, higher_floor)
            ],
        },
    }
    path = ROOT / "output" / "exposure-baseline.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
