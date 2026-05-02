from __future__ import annotations

import numpy as np
import pandas as pd


def _rsi(close: pd.Series, window: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(window).mean()
    loss = -delta.clip(upper=0).rolling(window).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def engineer_stock_features(df: pd.DataFrame) -> pd.DataFrame:
    frames = []
    for symbol, stock_df in df.groupby("symbol"):
        stock_df = stock_df.sort_values("date").copy()
        stock_df["daily_return"] = stock_df["close"].pct_change()
        stock_df["log_return"] = np.log(stock_df["close"] / stock_df["close"].shift(1))
        stock_df["sma_10"] = stock_df["close"].rolling(10).mean()
        stock_df["sma_20"] = stock_df["close"].rolling(20).mean()
        stock_df["sma_50"] = stock_df["close"].rolling(50).mean()
        stock_df["ema_12"] = stock_df["close"].ewm(span=12, adjust=False).mean()
        stock_df["ema_26"] = stock_df["close"].ewm(span=26, adjust=False).mean()
        stock_df["macd"] = stock_df["ema_12"] - stock_df["ema_26"]
        stock_df["macd_signal"] = stock_df["macd"].ewm(span=9, adjust=False).mean()
        stock_df["rsi_14"] = _rsi(stock_df["close"], 14)
        stock_df["volatility_14"] = stock_df["daily_return"].rolling(14).std() * np.sqrt(252)
        stock_df["volatility_30"] = stock_df["daily_return"].rolling(30).std() * np.sqrt(252)
        stock_df["volume_change"] = stock_df["volume"].pct_change()
        stock_df["price_to_sma_20"] = stock_df["close"] / stock_df["sma_20"] - 1
        stock_df["price_to_sma_50"] = stock_df["close"] / stock_df["sma_50"] - 1
        stock_df["target_next_return"] = stock_df["daily_return"].shift(-1)
        stock_df["target_up"] = (stock_df["target_next_return"] > 0).astype(int)
        frames.append(stock_df)

    engineered = pd.concat(frames, ignore_index=True)
    return engineered.replace([np.inf, -np.inf], np.nan).dropna().reset_index(drop=True)
