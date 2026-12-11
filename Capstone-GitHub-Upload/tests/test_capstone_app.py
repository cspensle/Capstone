import json
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from capstone_model import EXPOSURE_FILE, ROOT, baseline
from exposure_baseline import read_input


class CapstoneAppTest(unittest.TestCase):
    def metric(self, app, label):
        return next(metric for metric in app.metric if metric.label == label).value

    def enter_review(self, quote):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        next(b for b in app.button if b.label.startswith("DCF value")).click().run()
        next(box for box in app.selectbox if box.label == "Disclosure source").set_value("Microsoft FY2027 Q1 Form 10-Q").run()
        app.radio[0].set_value("Paste an AI response").run()
        app.text_input[0].set_value("Synthetic test fixture")
        app.text_area[0].set_value(json.dumps({
            "view": "mixed",
            "explanation": "Synthetic test for the quote guard and valuation workflow.",
            "findings": [{
                "passage_id": "P2",
                "quote": quote,
                "driver": "revenue_growth",
                "direction": "higher",
                "delta_pp": 1.5, "fiscal_year": 2027,
                "reason": "The excerpt attributes segment revenue growth to Azure.",
            }],
        }))
        next(button for button in app.button if button.label == "Check pasted response").click().run()
        self.assertEqual(len(app.exception), 0)
        return app

    def test_bad_quote_blocks_the_valuation_workflow(self):
        app = self.enter_review("Azure is guaranteed to double.")
        self.assertIn("Response blocked", app.error[0].value)
        self.assertTrue(any(b.label == "DCF value · $238.17" for b in app.button))
        self.assertFalse(any(button.label == "Approve and rerun DCF" for button in app.button))

    def test_verified_finding_and_approved_input_change_the_dcf_and_stress(self):
        app = self.enter_review("Agents and Infra revenue increased driven by Azure")
        self.assertTrue(any(b.label == "DCF value · $238.17" for b in app.button))

        self.assertEqual(next(number for number in app.number_input if number.label == "Change in percentage points").value, 1.5)
        self.assertNotEqual(self.metric(app, "DCF with proposed change"), "$238.17")
        app.text_area[1].set_value("Synthetic acceptance in the workflow test.")
        next(number for number in app.number_input if number.label == "Change in percentage points").set_value(4.0)
        with patch("streamlit.download_button") as download:
            next(button for button in app.button if button.label == "Approve and rerun DCF").click().run()
        exported = json.loads(download.call_args.args[1])
        self.assertEqual(exported["approved_change"], app.session_state["approved"])
        self.assertEqual(download.call_args.kwargs["file_name"], "capstone-approved-run.json")
        value = exported["approved_change"]["valuation"]["value_per_diluted_share_usd"]
        self.assertTrue(any(b.label == f"DCF value · ${value:,.2f}" for b in app.button))
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.error), 0)
        self.assertNotEqual(app.session_state["approved"]["valuation"]["value_per_diluted_share_usd"], baseline()["valuation"]["value_per_diluted_share_usd"])

        approved = app.session_state["approved"]
        base = baseline()
        self.assertAlmostEqual(approved["new_value"], 0.19)
        self.assertEqual(approved["valuation"]["cash_capex_usd_millions"], base["valuation"]["cash_capex_usd_millions"])
        self.assertEqual(approved["valuation"]["finance_lease_additions_usd_millions"], base["valuation"]["finance_lease_additions_usd_millions"])
        self.assertGreater(approved["stress"]["portfolios"][1]["four_company_impact"],
                           base["stress"]["portfolios"][1]["four_company_impact"])
        original = base["stress"]["nine_minus_six"]
        revised = approved["stress"]["nine_minus_six"]
        self.assertAlmostEqual(original["four_company_weight"], 0.0865824282)
        self.assertAlmostEqual(original["four_company_impact"], -0.0433396591)
        self.assertEqual(revised["four_company_weight"], original["four_company_weight"])
        self.assertEqual(revised["market_holds_impact"], 0)
        self.assertAlmostEqual(revised["four_company_impact"],
                               revised["four_company_weight"] * approved["stress"]["microsoft_price_shock"])

    def test_missing_holdings_withholds_the_app_results(self):
        def missing_holdings(filename):
            value = read_input(filename)
            if filename == EXPOSURE_FILE:
                del value["funds"]["VOO"]
            return value

        with patch("capstone_model.read_input", side_effect=missing_holdings):
            app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn("Results withheld", app.error[0].value)
        self.assertIn("VOO / Microsoft", app.error[0].value)
        self.assertEqual(len(app.metric), 0)

    def test_portfolio_studio_opens_on_editable_holdings_and_updates_dollars(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.title[0].value, "Portfolio Studio")
        self.assertEqual(app.tabs[0].label, "Your portfolio")
        self.assertEqual(len(app.sidebar.slider), 6)
        self.assertEqual(self.metric(app, "Estimated annual return"), "7.83%")
        self.assertEqual(self.metric(app, "Portfolio amount"), "$10,000.00")
        app.sidebar.number_input[0].set_value(20000.0).run()
        self.assertEqual(self.metric(app, "Portfolio amount"), "$20,000.00")
        next(button for button in app.sidebar.button if button.label == "Find minimum-risk allocation").click().run()
        self.assertTrue(any(button.label == "Apply allocation" for button in app.sidebar.button))
        next(button for button in app.sidebar.button if button.label == "Apply allocation").click().run()
        self.assertEqual(self.metric(app, "Total allocation"), "100.00%")
