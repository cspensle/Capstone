"""Validated monthly adjusted-price estimates for the Project 2 mandate."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd

TICKERS = ("VOO", "BND", "VGT", "VB", "VO", "VXUS")
DATA_DIR = Path(__file__).resolve().parent / "data" / "market"


@dataclass
class MarketData:
    prices: pd.DataFrame
    returns: pd.DataFrame
    annual_returns: pd.Series
    annual_covariance: pd.DataFrame
    metadata: dict


def validate_prices(prices, as_of, periods=60):
    if list(prices.columns) != list(TICKERS):
        raise ValueError("Price columns must match the six mandate tickers in their defined order.")
    if not isinstance(prices.index, pd.DatetimeIndex) or prices.index.hasnans:
        raise ValueError("Prices require valid date labels.")
    if prices.index.has_duplicates or not prices.index.is_monotonic_increasing:
        raise ValueError("Price dates must be unique and increasing.")
    end_month = pd.Timestamp(as_of).to_period("M") - 1
    expected = pd.period_range(end=end_month, periods=periods + 1, freq="M").to_timestamp("M")
    if not prices.index.equals(expected):
        raise ValueError(f"Expected {periods + 1} consecutive month-end prices ending {end_month}; missing, partial, stale, or future periods are not accepted.")
    values = prices.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Prices must be finite, positive, and complete. No gap filling is allowed.")


def estimate(prices, metadata):
    validate_prices(prices, metadata["decision_as_of"])
    returns = prices.pct_change(fill_method=None).iloc[1:]
    mu = returns.mean() * 12
    covariance = returns.cov(ddof=1) * 12
    if not np.isfinite(covariance.to_numpy()).all():
        raise ValueError("Covariance contains invalid values.")
    if not np.allclose(covariance, covariance.T, atol=1e-12):
        raise ValueError("Covariance is not symmetric.")
    if np.linalg.eigvalsh(covariance.to_numpy()).min() < -1e-12:
        raise ValueError("Covariance is not positive semidefinite.")
    return MarketData(prices, returns, mu, covariance, metadata)


def load_market_data(directory=DATA_DIR):
    directory = Path(directory)
    metadata = json.loads((directory / "metadata.json").read_text())
    raw_csv = (directory / "prices.csv").read_bytes()
    if sha256(raw_csv).hexdigest() != metadata["prices_sha256"]:
        raise ValueError("Price-file checksum mismatch. Rebuild and validate the dataset before use.")
    prices = pd.read_csv(directory / "prices.csv", index_col="Date", parse_dates=True)
    return estimate(prices, metadata)


def portfolio_metrics(weights, market):
    if set(weights) != set(TICKERS):
        raise ValueError("Portfolio must contain exactly the eligible tickers.")
    vector = np.array([weights[t] for t in TICKERS], dtype=float)
    if not np.isfinite(vector).all() or (vector < 0).any() or abs(vector.sum() - 1) > 1e-9:
        raise ValueError("Return and risk require nonnegative weights totaling 100%.")
    expected = float(vector @ market.annual_returns.loc[list(TICKERS)].to_numpy())
    variance = float(vector @ market.annual_covariance.loc[list(TICKERS), list(TICKERS)].to_numpy() @ vector)
    if variance < -1e-12:
        raise ValueError("Negative portfolio variance.")
    return expected, float(np.sqrt(max(0.0, variance)))
