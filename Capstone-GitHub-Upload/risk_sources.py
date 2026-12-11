"""Public article text and completed Microsoft trading sessions."""
from datetime import datetime
from math import isfinite
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import requests


def read_article(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Enter a public HTTPS link.")
    # The app connects only to the public reader service.
    response = requests.get("https://r.jina.ai/" + url, timeout=(4, 35),
                            headers={"Accept": "application/json"}, allow_redirects=False)
    response.raise_for_status()
    data = response.json().get("data") or {}
    body = (data.get("content") or "").strip()
    if len(body) < 100:
        raise ValueError("The source did not return readable article text.")
    return {"title": data.get("title") or parsed.hostname, "url": url,
            "available_date": data.get("publishedTime") or "Publication date unavailable",
            "passages": [{"id": "P1", "text": body[:24000], "driver": "unclassified"}]}


def latest_close():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/MSFT"
    response = requests.get(url, params={"range": "5d", "interval": "1d"},
                            headers={"User-Agent": "Mozilla/5.0"}, timeout=(2, 3))
    response.raise_for_status()
    result = response.json()["chart"]["result"][0]
    eastern = ZoneInfo("America/New_York")
    now = datetime.now(eastern)
    end = result["meta"]["currentTradingPeriod"]["regular"]["end"]
    prices = result["indicators"]["quote"][0]["close"]
    for timestamp, price in reversed(list(zip(result["timestamp"], prices))):
        day = datetime.fromtimestamp(timestamp, eastern).date()
        if day == now.date() and now.timestamp() < end:
            continue
        if day <= now.date() and price and isfinite(price) and price > 0:
            return day.isoformat(), round(price, 2)
    raise ValueError("No completed session returned.")
