"""Evaluate the proposed range, return cushion, and chronological holdout."""

import json
from dataclasses import asdict, replace

from exposure_baseline import ROOT, RUN_FILES, evaluate, read_input
from market_data import load_market_data, portfolio_metrics
from optimizer import MANDATE, optimize_portfolio, rule_checks


EXPERIMENT = replace(MANDATE, minimum_return=0.09)
RETURN_HAIRCUT = 0.02
ONE_WAY_COST_BPS = 10.0
ANNUAL_ONE_WAY_TURNOVER = 0.25
COST_DRAG = ONE_WAY_COST_BPS / 10_000 * ANNUAL_ONE_WAY_TURNOVER
STRESS_VOO_CAP = 0.40
ILLUSTRATIVE_MSFT_LOSS_BUDGET = 0.005
TRAINING_MONTHS = 36


def with_returns(market, returns):
    return replace(
        market,
        returns=returns,
        annual_returns=returns.mean() * 12,
        annual_covariance=returns.cov(ddof=1) * 12,
    )


def window_dates(returns):
    return [returns.index[0].date().isoformat(), returns.index[-1].date().isoformat()]


def band_endpoint(voo):
    return {"VOO": voo, "BND": 0.20, "VGT": 0.0, "VB": 0.10, "VO": 0.10,
            "VXUS": 0.60 - voo}


def compare(weights, market):
    estimated_return, volatility = portfolio_metrics(weights, market)
    return {
        "annual_arithmetic_return": estimated_return,
        "annualized_volatility": volatility,
        "standing_6_percent_rules": rule_checks(weights, market, MANDATE),
        "experimental_9_percent_rules": rule_checks(weights, market, EXPERIMENT),
    }


def holdout(market):
    train = with_returns(market, market.returns.iloc[:TRAINING_MONTHS])
    test = with_returns(market, market.returns.iloc[TRAINING_MONTHS:])
    selections = []
    for limits in (MANDATE, EXPERIMENT):
        selection = optimize_portfolio(train, limits)
        record = {"training_return_floor": limits.minimum_return, "fit": asdict(selection)}
        if selection.weights:
            values = test.returns.loc[:, list(selection.weights)] @ list(selection.weights.values())
            record["holdout"] = compare(selection.weights, test)
            record["holdout"]["annualized_compound_return"] = (
                float((1 + values).prod()) ** (12 / len(values)) - 1
            )
        selections.append(record)
    return {
        "training_window": window_dates(train.returns),
        "holdout_window": window_dates(test.returns),
        "holdout_assumptions": "Weights selected using training observations only and rebalanced monthly at no cost. Uses the saved vendor vintage.",
        "selections": selections,
    }


def build_report():
    market = load_market_data()
    base, higher = [read_input(filename) for filename in RUN_FILES]
    portfolios = {
        "band_low_voo": band_endpoint(0.22),
        "standing_6_percent_optimum": base["result"]["weights"],
        "band_high_voo": band_endpoint(0.25),
        "experimental_9_percent_optimum": higher["result"]["weights"],
    }
    shock = read_input("microsoft-valuation-cases.json")["relative_dcf_value_change"]
    holdings = read_input("microsoft-equity-weights.json")["funds"]
    stress_windows = {}
    for months in (60, 36):
        window = with_returns(market, market.returns.tail(months))
        stressed = replace(window, annual_returns=window.annual_returns - RETURN_HAIRCUT - COST_DRAG)
        stress_windows[str(months)] = {
            "window": window_dates(window.returns),
            "unchanged_allocations": {
                name: {
                    **compare(weights, stressed),
                    "passes_experimental_40_percent_voo_cap": weights["VOO"] <= STRESS_VOO_CAP,
                }
                for name, weights in portfolios.items()
            },
            "reruns_with_40_percent_voo_cap": {
                label: asdict(optimize_portfolio(stressed, replace(limits, maximum_voo=STRESS_VOO_CAP)))
                for label, limits in (("standing_6_percent", MANDATE), ("experimental_9_percent", EXPERIMENT))
            },
        }

    rows = {}
    for name, weights in portfolios.items():
        unshocked = compare(weights, market)
        run = higher if name == "experimental_9_percent_optimum" else base
        scenario = {**run, "result": {**run["result"], "weights": weights}}
        microsoft = evaluate(scenario, holdings, shock)
        loss = -microsoft["portfolio_return_impact"]
        rows[name] = {
            "weights": weights,
            "base": unshocked,
            "parallel_return_haircut_capacity_after_cost": {
                "standing_6_percent": unshocked["annual_arithmetic_return"] - COST_DRAG - MANDATE.minimum_return,
                "experimental_9_percent": unshocked["annual_arithmetic_return"] - COST_DRAG - EXPERIMENT.minimum_return,
            },
            "microsoft_equity_exposure": microsoft["microsoft_exposure"],
            "microsoft_scenario_loss": loss,
            "illustrative_microsoft_loss_budget_pass": loss <= ILLUSTRATIVE_MSFT_LOSS_BUDGET,
        }

    return {
        "decision_date": market.metadata["decision_as_of"],
        "prices_sha256": market.metadata["prices_sha256"],
        "full_estimate_window": window_dates(market.returns),
        "standing_mandate": asdict(MANDATE),
        "experimental_limits": asdict(EXPERIMENT),
        "one_way_cost_bps": ONE_WAY_COST_BPS,
        "assumed_annual_one_way_turnover": ANNUAL_ONE_WAY_TURNOVER,
        "annual_cost_drag": COST_DRAG,
        "parallel_annual_return_haircut": RETURN_HAIRCUT,
        "stress_reoptimization_voo_cap": STRESS_VOO_CAP,
        "microsoft_dcf_relative_shock": shock,
        "illustrative_microsoft_loss_budget": ILLUSTRATIVE_MSFT_LOSS_BUDGET,
        "portfolios": rows,
        "combined_stress": stress_windows,
        "chronological_holdout": holdout(market),
        "bond_cap_sensitivity_at_9_percent": asdict(
            optimize_portfolio(market, replace(EXPERIMENT, maximum_bnd=0.19))
        ),
    }


if __name__ == "__main__":
    path = ROOT / "output" / "portfolio-validation.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(build_report(), indent=2) + "\n", encoding="utf-8")
    print(path.relative_to(ROOT))
