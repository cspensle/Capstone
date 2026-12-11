import unittest

from exposure_baseline import RUN_FILES, evaluate, read_input


class ExposureBaselineTest(unittest.TestCase):
    def test_allocated_fund_requires_holdings_evidence(self):
        holdings = read_input("microsoft-equity-weights.json")["funds"]
        del holdings["VOO"]
        with self.assertRaisesRegex(ValueError, "VOO"):
            evaluate(read_input(RUN_FILES[0]), holdings)

    def test_workbench_shock_reconciles_to_both_allocations(self):
        holdings = read_input("microsoft-equity-weights.json")["funds"]
        valuation = read_input("microsoft-valuation-cases.json")
        cases = valuation["scenarios"]
        shock = (
            cases["downside"]["fcff_dcf_value_per_diluted_share_usd"]
            / cases["base"]["fcff_dcf_value_per_diluted_share_usd"]
            - 1
        )
        self.assertAlmostEqual(shock, valuation["relative_dcf_value_change"])
        for filename, expected_impact in zip(RUN_FILES, (-0.0028714, -0.0068025)):
            with self.subTest(filename=filename):
                result = evaluate(read_input(filename), holdings, shock)
                self.assertAlmostEqual(result["portfolio_return_impact"], expected_impact, places=6)
