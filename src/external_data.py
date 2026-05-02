from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable

import pandas as pd
import requests


DEFAULT_YAHOO_SYMBOLS = {
    "RELIANCE.NS": ("RELIANCE", "Energy"),
    "TCS.NS": ("TCS", "IT"),
    "HDFCBANK.NS": ("HDFCBANK", "Banking"),
    "INFY.NS": ("INFY", "IT"),
    "ICICIBANK.NS": ("ICICIBANK", "Banking"),
    "HINDUNILVR.NS": ("HINDUNILVR", "FMCG"),
    "BHARTIARTL.NS": ("BHARTIARTL", "Telecom"),
    "LT.NS": ("LT", "Infrastructure"),
    "MARUTI.NS": ("MARUTI", "Auto"),
    "SUNPHARMA.NS": ("SUNPHARMA", "Pharma"),
}


def _chart_url(symbol: str, range_value: str, interval: str) -> str:
    return f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={range_value}&interval={interval}"


def fetch_yahoo_chart(symbol: str, range_value: str = "2y", interval: str = "1d") -> pd.DataFrame:
    session = requests.Session()
    session.trust_env = False
    response = session.get(
        _chart_url(symbol, range_value, interval),
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    result = payload["chart"]["result"][0]
    timestamps = result["timestamp"]
    quote = result["indicators"]["quote"][0]

    df = pd.DataFrame(
        {
            "date": [datetime.fromtimestamp(ts, tz=timezone.utc).date().isoformat() for ts in timestamps],
            "open": quote["open"],
            "high": quote["high"],
            "low": quote["low"],
            "close": quote["close"],
            "volume": quote["volume"],
        }
    )
    return df.dropna(subset=["open", "high", "low", "close", "volume"])


def fetch_indian_stock_universe(
    symbols: dict[str, tuple[str, str]] | None = None,
    range_value: str = "2y",
    interval: str = "1d",
) -> pd.DataFrame:
    symbols = symbols or DEFAULT_YAHOO_SYMBOLS
    frames = []
    failures = []

    for yahoo_symbol, (symbol, sector) in symbols.items():
        try:
            df = fetch_yahoo_chart(yahoo_symbol, range_value=range_value, interval=interval)
            df["symbol"] = symbol
            df["yahoo_symbol"] = yahoo_symbol
            df["sector"] = sector
            frames.append(df)
        except Exception as exc:
            failures.append(f"{yahoo_symbol}: {exc}")

    if not frames:
        raise RuntimeError("No external stock data could be fetched. " + " | ".join(failures))

    result = pd.concat(frames, ignore_index=True)
    result.attrs["failures"] = failures
    return result


def parse_symbol_list(values: Iterable[str]) -> dict[str, tuple[str, str]]:
    parsed = {}
    for value in values:
        yahoo_symbol = value.strip().upper()
        if not yahoo_symbol:
            continue
        clean = yahoo_symbol.replace(".NS", "")
        parsed[yahoo_symbol if yahoo_symbol.endswith(".NS") else f"{yahoo_symbol}.NS"] = (clean, "Custom")
    return parsed
