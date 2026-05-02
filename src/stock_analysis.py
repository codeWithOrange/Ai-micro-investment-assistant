from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np
import pandas as pd

from .config import ENGINEERED_STOCK_DATA_PATH, STOCK_DATA_PATH

STOCKS = [
    ("RELIANCE", "Energy"),
    ("TCS", "IT"),
    ("HDFCBANK", "Banking"),
    ("INFY", "IT"),
    ("ICICIBANK", "Banking"),
    ("HINDUNILVR", "FMCG"),
    ("BHARTIARTL", "Telecom"),
    ("LT", "Infrastructure"),
    ("MARUTI", "Auto"),
    ("SUNPHARMA", "Pharma"),
]


@dataclass
class StockPick:
    symbol: str
    sector: str
    score: float
    six_month_return_pct: float
    volatility_pct: float
    momentum_pct: float
    max_drawdown_pct: float
    rationale: str


@dataclass
class StockProfile:
    symbol: str
    sector: str
    latest_price: float
    score: float
    one_month_return_pct: float
    three_month_return_pct: float
    six_month_return_pct: float
    volatility_pct: float
    max_drawdown_pct: float
    average_volume: int
    risk_label: str
    trend_label: str


def generate_stock_universe_data(days: int = 520, seed: int = 21) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=days)
    rows = []

    for index, (symbol, sector) in enumerate(STOCKS):
        base_price = rng.uniform(450, 4200)
        drift = rng.uniform(0.00015, 0.00075)
        volatility = rng.uniform(0.009, 0.022)
        cycle = np.sin(np.linspace(0, 10 + index * 0.4, days)) * rng.uniform(
            0.0006, 0.0022
        )
        shocks = rng.normal(0, volatility, days)
        returns = drift + cycle + shocks
        close = base_price * np.cumprod(1 + returns)
        volume = rng.uniform(4_000_000, 65_000_000) * (
            1 + rng.normal(0, 0.18, days)
        ).clip(0.45, 1.8)

        stock_df = pd.DataFrame(
            {
                "date": dates,
                "symbol": symbol,
                "sector": sector,
                "close": close,
                "volume": volume,
            }
        )
        stock_df["daily_return"] = stock_df["close"].pct_change().fillna(0)
        rows.append(stock_df)

    return pd.concat(rows, ignore_index=True)


def _max_drawdown(close: pd.Series) -> float:
    running_max = close.cummax()
    drawdown = close / running_max - 1
    return float(drawdown.min())


def _score_stock(stock_df: pd.DataFrame) -> tuple[float, float, float, float, float]:
    six_month_return = float(stock_df["close"].iloc[-1] / stock_df["close"].iloc[0] - 1)
    volatility = float(stock_df["daily_return"].std() * np.sqrt(252))
    momentum = float(
        stock_df["close"].iloc[-1] / stock_df["close"].tail(22).iloc[0] - 1
    )
    max_drawdown = _max_drawdown(stock_df["close"])
    sharpe_like = six_month_return / (volatility + 1e-8)
    score = sharpe_like * 45 + six_month_return * 35 + momentum * 20 + max_drawdown * 18
    return score, six_month_return, volatility, momentum, max_drawdown


def stock_profiles(df: pd.DataFrame) -> List[StockProfile]:
    profiles = []
    for symbol, stock_df in df.groupby("symbol"):
        stock_df = stock_df.sort_values("date").tail(126)
        if len(stock_df) < 60:
            continue

        sector = str(stock_df["sector"].iloc[-1])
        score, six_month_return, volatility, momentum, max_drawdown = _score_stock(
            stock_df
        )
        three_month_return = float(
            stock_df["close"].iloc[-1] / stock_df["close"].tail(63).iloc[0] - 1
        )
        risk_label = (
            "High"
            if volatility > 0.34 or max_drawdown < -0.18
            else "Medium" if volatility > 0.24 else "Low"
        )
        trend_label = (
            "Positive"
            if momentum > 0.03
            else "Negative" if momentum < -0.03 else "Flat"
        )

        profiles.append(
            StockProfile(
                symbol=symbol,
                sector=sector,
                latest_price=round(float(stock_df["close"].iloc[-1]), 2),
                score=round(score, 3),
                one_month_return_pct=round(momentum * 100, 2),
                three_month_return_pct=round(three_month_return * 100, 2),
                six_month_return_pct=round(six_month_return * 100, 2),
                volatility_pct=round(volatility * 100, 2),
                max_drawdown_pct=round(max_drawdown * 100, 2),
                average_volume=int(stock_df["volume"].mean()),
                risk_label=risk_label,
                trend_label=trend_label,
            )
        )

    return sorted(profiles, key=lambda profile: profile.score, reverse=True)


def rank_stocks(df: pd.DataFrame, top_n: int = 3) -> List[StockPick]:
    picks = []
    for profile in stock_profiles(df)[:top_n]:
        rationale = (
            f"{profile.symbol} ranks well because its six-month return is {profile.six_month_return_pct:.2f}%, "
            f"one-month momentum is {profile.one_month_return_pct:.2f}%, and annualized volatility is {profile.volatility_pct:.2f}%."
        )
        picks.append(
            StockPick(
                symbol=profile.symbol,
                sector=profile.sector,
                score=profile.score,
                six_month_return_pct=profile.six_month_return_pct,
                volatility_pct=profile.volatility_pct,
                momentum_pct=profile.one_month_return_pct,
                max_drawdown_pct=profile.max_drawdown_pct,
                rationale=rationale,
            )
        )

    return picks


def find_stock_profile(df: pd.DataFrame, symbol: str) -> StockProfile | None:
    symbol = symbol.upper()
    for profile in stock_profiles(df):
        if profile.symbol == symbol:
            return profile
    return None


def load_stock_data(path=None) -> pd.DataFrame:
    path = path or (
        ENGINEERED_STOCK_DATA_PATH
        if ENGINEERED_STOCK_DATA_PATH.exists()
        else STOCK_DATA_PATH
    )
    return pd.read_csv(path)
