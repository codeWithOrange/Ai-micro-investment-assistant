from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from .config import LSTM_MODEL_PATH, MARKET_DATA_PATH


FEATURES = ["return", "ma_7", "ma_21", "volatility_14", "volume_change"]
SEQUENCE_LENGTH = 30


class MarketLSTM(nn.Module):
    def __init__(self, input_size: int, hidden_size: int = 32, layers: int = 1) -> None:
        super().__init__()
        self.lstm = nn.LSTM(input_size=input_size, hidden_size=hidden_size, num_layers=layers, batch_first=True)
        self.head = nn.Sequential(nn.Linear(hidden_size, 16), nn.ReLU(), nn.Linear(16, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        output, _ = self.lstm(x)
        return self.head(output[:, -1, :]).squeeze(-1)


@dataclass
class MarketForecast:
    next_day_return_pct: float
    trend: str
    confidence: str


def generate_market_data(days: int = 1600, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=days)
    drift = 0.00035
    cycle = np.sin(np.linspace(0, 20, days)) * 0.0018
    shocks = rng.normal(0, 0.0105, days)
    returns = drift + cycle + shocks
    close = 18000 * np.cumprod(1 + returns)
    volume = 220_000_000 * (1 + rng.normal(0, 0.12, days)).clip(0.65, 1.55)

    df = pd.DataFrame({"date": dates, "close": close, "volume": volume})
    df["return"] = df["close"].pct_change().fillna(0)
    df["ma_7"] = df["close"].pct_change(7).fillna(0)
    df["ma_21"] = df["close"].pct_change(21).fillna(0)
    df["volatility_14"] = df["return"].rolling(14).std().fillna(df["return"].std())
    df["volume_change"] = df["volume"].pct_change().fillna(0)
    df["target_next_return"] = df["return"].shift(-1).fillna(0)
    return df


def make_sequences(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, Dict[str, list]]:
    values = df[FEATURES].to_numpy(dtype=np.float32)
    target = df["target_next_return"].to_numpy(dtype=np.float32)
    mean = values.mean(axis=0)
    std = values.std(axis=0) + 1e-8
    scaled = (values - mean) / std

    x, y = [], []
    for index in range(SEQUENCE_LENGTH, len(df) - 1):
        x.append(scaled[index - SEQUENCE_LENGTH : index])
        y.append(target[index])

    scaler = {"mean": mean.tolist(), "std": std.tolist()}
    return np.asarray(x, dtype=np.float32), np.asarray(y, dtype=np.float32), scaler


def train_lstm(data_path=MARKET_DATA_PATH, model_path=LSTM_MODEL_PATH) -> dict:
    df = pd.read_csv(data_path)
    x, y, scaler = make_sequences(df)
    split = int(len(x) * 0.8)
    train_ds = TensorDataset(torch.tensor(x[:split]), torch.tensor(y[:split]))
    test_x = torch.tensor(x[split:])
    test_y = torch.tensor(y[split:])

    model = MarketLSTM(input_size=len(FEATURES))
    optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
    loss_fn = nn.MSELoss()
    loader = DataLoader(train_ds, batch_size=64, shuffle=True)

    model.train()
    for _ in range(12):
        for batch_x, batch_y in loader:
            optimizer.zero_grad()
            loss = loss_fn(model(batch_x), batch_y)
            loss.backward()
            optimizer.step()

    model.eval()
    with torch.no_grad():
        predictions = model(test_x)
        mae = torch.mean(torch.abs(predictions - test_y)).item()
        direction_accuracy = ((predictions >= 0) == (test_y >= 0)).float().mean().item()

    torch.save(
        {
            "model_state": model.state_dict(),
            "features": FEATURES,
            "sequence_length": SEQUENCE_LENGTH,
            "scaler": scaler,
            "metrics": {"lstm_return_mae": round(mae, 5), "lstm_direction_accuracy": round(direction_accuracy, 4)},
        },
        model_path,
    )
    return {"lstm_return_mae": round(mae, 5), "lstm_direction_accuracy": round(direction_accuracy, 4)}


def load_lstm(model_path=LSTM_MODEL_PATH) -> dict:
    checkpoint = torch.load(model_path, map_location="cpu")
    model = MarketLSTM(input_size=len(checkpoint["features"]))
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    checkpoint["model"] = model
    return checkpoint


def forecast_next_day(df: pd.DataFrame, checkpoint: dict) -> MarketForecast:
    features = checkpoint["features"]
    scaler = checkpoint["scaler"]
    values = df[features].tail(checkpoint["sequence_length"]).to_numpy(dtype=np.float32)
    scaled = (values - np.asarray(scaler["mean"], dtype=np.float32)) / np.asarray(scaler["std"], dtype=np.float32)
    x = torch.tensor(scaled[None, :, :], dtype=torch.float32)
    with torch.no_grad():
        next_return = float(checkpoint["model"](x).item())

    pct = next_return * 100
    if pct > 0.25:
        trend = "Bullish"
    elif pct < -0.25:
        trend = "Bearish"
    else:
        trend = "Sideways"
    confidence = "Higher" if abs(pct) >= 0.5 else "Moderate" if abs(pct) >= 0.2 else "Low"
    return MarketForecast(next_day_return_pct=round(pct, 3), trend=trend, confidence=confidence)
