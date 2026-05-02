from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.config import DATA_DIR, DATA_PATH
from src.data_generation import generate_microinvestment_data


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic micro-investment training data.")
    parser.add_argument("--rows", type=int, default=6000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_microinvestment_data(rows=args.rows, seed=args.seed)
    df.to_csv(DATA_PATH, index=False)
    print(f"Generated {len(df)} rows at {DATA_PATH}")


if __name__ == "__main__":
    main()
