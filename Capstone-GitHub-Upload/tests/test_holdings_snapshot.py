import json
import unittest
from pathlib import Path

from data.holdings.build_snapshot import build_snapshot


class HoldingsSnapshotTest(unittest.TestCase):
    def test_archived_filings_reproduce_the_snapshot_and_comparison(self):
        snapshot = build_snapshot()
        record = Path(__file__).resolve().parents[1] / "data/holdings/four-company-exposure.json"
        self.assertEqual(snapshot, json.loads(record.read_text(encoding="utf-8")))

        voo = snapshot["funds"]["VOO"]
        self.assertAlmostEqual(
            voo["weights_by_issuer"]["Alphabet"],
            voo["weights_by_security"]["GOOG"] + voo["weights_by_security"]["GOOGL"],
        )
        self.assertAlmostEqual(snapshot["portfolio_exposures"]["6%"]["four_company_weight"], 0.0632419204)
        self.assertAlmostEqual(snapshot["portfolio_exposures"]["9%"]["four_company_weight"], 0.1498243486)
