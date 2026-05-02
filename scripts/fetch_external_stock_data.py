from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.config import DATA_DIR, ENGINEERED_STOCK_DATA_PATH, EXTERNAL_STOCK_DATA_PATH, METRICS_PATH, STOCK_DATA_REFRESH_PATH
from src.external_data import fetch_indian_stock_universe, parse_symbol_list
from src.feature_engineering import engineer_stock_features


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch external NSE stock history and engineer features.")
    parser.add_argument("--range", dest="range_value", default="2y", help="Yahoo range, for example 1y, 2y, 5y.")
    parser.add_argument("--interval", default="1d", help="Yahoo interval, for example 1d or 1wk.")
    parser.add_argument("--symbols", nargs="*", default=None, help="Optional symbols such as RELIANCE.NS TCS.NS INFY.NS.")
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    symbols = parse_symbol_list(args.symbols) if args.symbols else None
    raw = fetch_indian_stock_universe(symbols=symbols, range_value=args.range_value, interval=args.interval)
    raw.to_csv(EXTERNAL_STOCK_DATA_PATH, index=False)

    engineered = engineer_stock_features(raw)
    engineered.to_csv(ENGINEERED_STOCK_DATA_PATH, index=False)

    refreshed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    refresh_metadata = {
        "refreshed_at": refreshed_at,
        "source": "Yahoo Finance chart API",
        "range": args.range_value,
        "interval": args.interval,
        "raw_rows": int(len(raw)),
        "engineered_rows": int(len(engineered)),
        "symbols": int(raw["symbol"].nunique()),
    }
    STOCK_DATA_REFRESH_PATH.write_text(json.dumps(refresh_metadata, indent=2), encoding="utf-8")

    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8")) if METRICS_PATH.exists() else {}
    metrics.update(
        {
            "external_stock_rows": int(len(raw)),
            "engineered_stock_rows": int(len(engineered)),
            "external_stock_symbols": int(raw["symbol"].nunique()),
            "engineered_feature_columns": int(len(engineered.columns)),
            "stock_data_last_refresh": refreshed_at,
        }
    )
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"Fetched {len(raw)} rows at {EXTERNAL_STOCK_DATA_PATH}")
    print(f"Saved {len(engineered)} engineered rows at {ENGINEERED_STOCK_DATA_PATH}")
    failures = raw.attrs.get("failures", [])
    if failures:
        print("Some symbols failed:")
        for failure in failures:
            print(f"- {failure}")


if __name__ == "__main__":
    main()
