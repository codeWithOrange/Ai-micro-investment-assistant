from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.config import DATA_DIR, MARKET_DATA_PATH, STOCK_DATA_PATH
from src.market_lstm import generate_market_data
from src.stock_analysis import generate_stock_universe_data


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic Indian stock-market time-series data.")
    parser.add_argument("--days", type=int, default=1600)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_market_data(days=args.days, seed=args.seed)
    df.to_csv(MARKET_DATA_PATH, index=False)
    print(f"Generated {len(df)} market rows at {MARKET_DATA_PATH}")
    stocks = generate_stock_universe_data(days=max(520, args.days // 2), seed=args.seed + 14)
    stocks.to_csv(STOCK_DATA_PATH, index=False)
    print(f"Generated {len(stocks)} stock rows at {STOCK_DATA_PATH}")


if __name__ == "__main__":
    main()
