"""Compare the frozen Project 1 path with a constant five-year growth assumption."""
import argparse
import json

from capstone_model import EXPOSURE_FILE, MARKET_FILE, stress_portfolios, valuate_assumptions
from exposure_baseline import read_input
from proforma import YEARS
from workbench import scenario_assumptions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--growth-percent", type=float, required=True)
    rate = parser.parse_args().growth_percent / 100
    reference = read_input(MARKET_FILE)
    exposure = read_input(EXPOSURE_FILE)
    record = {"market_reference": reference, "fiscal_years": YEARS}
    for case in ("original", "sustained"):
        assumptions = scenario_assumptions()
        if case == "sustained":
            assumptions["revenue_growth"] = [rate] * len(YEARS)
        valuation = valuate_assumptions(assumptions)
        value = valuation["value_per_diluted_share_usd"]
        record[case] = {
            "growth_rates": assumptions["revenue_growth"],
            "dcf_usd_per_share": value,
            "stress": stress_portfolios(exposure, reference["regular_session_close"], value),
        }
    print(json.dumps(record, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
