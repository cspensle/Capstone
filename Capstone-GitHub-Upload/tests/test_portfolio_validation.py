import unittest

from portfolio_validation import build_report


class PortfolioValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()

    def test_both_band_endpoints_pass_base_but_fail_standing_floor_under_stress(self):
        stressed = self.report["combined_stress"]["60"]["unchanged_allocations"]
        for key in ("band_low_voo", "band_high_voo"):
            with self.subTest(key=key):
                nominal = self.report["portfolios"][key]
                self.assertTrue(all(nominal["base"]["standing_6_percent_rules"].values()))
                self.assertFalse(stressed[key]["standing_6_percent_rules"]["Return ≥ 6%"])

    def test_higher_target_uses_separate_return_floor_and_concentration_cap(self):
        comparison = self.report["combined_stress"]["60"]["unchanged_allocations"]
        stressed = comparison["experimental_9_percent_optimum"]
        self.assertTrue(stressed["standing_6_percent_rules"]["Return ≥ 6%"])
        self.assertFalse(stressed["experimental_9_percent_rules"]["Return ≥ 9%"])
        self.assertFalse(stressed["passes_experimental_40_percent_voo_cap"])
        self.assertFalse(
            self.report["portfolios"]["experimental_9_percent_optimum"][
                "illustrative_microsoft_loss_budget_pass"
            ]
        )

    def test_holdout_follows_training_and_uses_different_weights(self):
        holdout = self.report["chronological_holdout"]
        self.assertLess(holdout["training_window"][-1], holdout["holdout_window"][0])
        for trained, nominal in zip(
            holdout["selections"], ("standing_6_percent_optimum", "experimental_9_percent_optimum")
        ):
            self.assertEqual(trained["fit"]["status"], "optimal")
            self.assertNotEqual(trained["fit"]["weights"], self.report["portfolios"][nominal]["weights"])
