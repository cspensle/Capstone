"""Rebuild the capstone's common-stock exposure from saved SEC N-PORT filings."""

import gzip
import hashlib
import json
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SECURITIES = {
    "MSFT": ("Microsoft", "594918104"),
    "GOOGL": ("Alphabet", "02079K305"),
    "GOOG": ("Alphabet", "02079K107"),
    "NVDA": ("NVIDIA", "67066G104"),
    "AAPL": ("Apple", "037833100"),
}
ISSUERS = dict.fromkeys(issuer for issuer, _ in SECURITIES.values())
TICKERS_BY_CUSIP = {cusip: ticker for ticker, (_, cusip) in SECURITIES.items()}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inspect_filing(receipt):
    raw = gzip.decompress((ROOT / receipt["archive"]).read_bytes())
    if hashlib.sha256(raw).hexdigest() != receipt["xml_sha256"]:
        raise ValueError(f"SEC source checksum mismatch: {receipt['archive']}")
    filing = ET.fromstring(raw)
    series = filing.findtext(".//{*}seriesId")
    if series != receipt["series_id"]:
        raise ValueError(f"Unexpected SEC series: {series}")
    net_assets = Decimal(filing.findtext(".//{*}netAssets"))
    if net_assets <= 0 or Decimal(filing.findtext(".//{*}assetsAttrMiscSec")) != 0:
        raise ValueError(f"Unreconcilable or unclassified fund assets: {series}")

    positions = filing.findall(".//{*}invstOrSec")
    if not positions:
        raise ValueError(f"Empty SEC schedule: {series}")
    holdings = dict.fromkeys(SECURITIES, Decimal(0))
    matches = []
    for position in positions:
        cusip = position.findtext("{*}cusip")
        ticker = TICKERS_BY_CUSIP.get(cusip)
        asset_class = position.findtext("{*}assetCat")
        name = position.findtext("{*}name", "")
        issuer_prefixes = ("microsoft corp", "alphabet inc", "nvidia corp", "apple inc")
        if asset_class == "EC" and name.lower().startswith(issuer_prefixes) and ticker is None:
            raise ValueError(f"Additional issuer equity requires review: {name}, {cusip}")
        if ticker is None:
            continue
        if asset_class != "EC" or position.findtext("{*}payoffProfile") != "Long":
            raise ValueError(f"Unexpected classification for common stock: {series} {ticker}")
        weight = Decimal(position.findtext("{*}pctVal")) / 100
        value = Decimal(position.findtext("{*}valUSD"))
        if abs(weight - value / net_assets) > Decimal("0.00000001"):
            raise ValueError(f"SEC percentage and dollar weight differ: {series} {ticker}")
        holdings[ticker] += weight
        matches.append({"ticker": ticker, "cusip": cusip, "name": name,
                        "value_usd": str(value), "net_asset_weight": float(weight)})

    issuer_weights = dict.fromkeys(ISSUERS, Decimal(0))
    for ticker, weight in holdings.items():
        issuer_weights[SECURITIES[ticker][0]] += weight
    return {
        "snapshot_date": filing.findtext(".//{*}repPdDate"),
        "series_name": filing.findtext(".//{*}seriesName"),
        "fund_net_assets_usd": str(net_assets),
        "full_schedule_positions_checked": len(positions),
        "matched_common_stock_positions": matches,
        "weights_by_security": {ticker: float(w) for ticker, w in holdings.items()},
        "weights_by_issuer": {issuer: float(w) for issuer, w in issuer_weights.items()},
        "four_company_weight": float(sum(issuer_weights.values())),
    }


def build_snapshot():
    receipts = read_json(ROOT / "source-receipts.json")
    funds = {fund: inspect_filing(receipt) for fund, receipt in receipts.items()}
    portfolios = {}
    for floor, filename in (("6%", "project-2-floor-06.json"), ("9%", "project-2-floor-09.json")):
        allocation = read_json(ROOT.parent / filename)["result"]["weights"]
        if set(allocation) != set(funds) or abs(sum(allocation.values()) - 1) > 1e-9:
            raise ValueError(f"Unexpected fund coverage in the {floor} allocation")
        weights_by_issuer = {
            issuer: sum(allocation[fund] * funds[fund]["weights_by_issuer"][issuer] for fund in funds)
            for issuer in ISSUERS
        }
        portfolios[floor] = {
            "source": filename,
            "etf_weights": allocation,
            "weights_by_issuer": weights_by_issuer,
            "four_company_weight": sum(weights_by_issuer.values()),
        }
    return {
        "comparison_as_of": "2026-12-09",
        "allocation_decision_as_of": "2026-11-23",
        "scope": "Direct common-stock positions reported by each fund series. Weight is a fraction of net assets. Alphabet combines its Class A and Class C shares.",
        "funds": funds,
        "portfolio_exposures": portfolios,
    }


if __name__ == "__main__":
    snapshot = build_snapshot()
    (ROOT / "four-company-exposure.json").write_text(
        json.dumps(snapshot, indent=2) + "\n", encoding="utf-8"
    )
