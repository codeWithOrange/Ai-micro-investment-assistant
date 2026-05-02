from __future__ import annotations

from typing import Dict

import pandas as pd

from .config import FEATURE_COLUMNS


def profile_to_frame(profile: Dict[str, object]) -> pd.DataFrame:
    row = {column: profile[column] for column in FEATURE_COLUMNS}
    return pd.DataFrame([row], columns=FEATURE_COLUMNS)


def free_cash(profile: Dict[str, object]) -> float:
    return float(profile["monthly_income"]) - float(profile["monthly_expenses"]) - float(profile["debt_payment"])


def allocation_for_bucket(bucket: str) -> Dict[str, int]:
    if bucket == "Growth":
        return {"Equity index fund": 70, "Bond fund": 15, "Cash buffer": 10, "Gold/REIT": 5}
    if bucket == "Balanced":
        return {"Equity index fund": 50, "Bond fund": 30, "Cash buffer": 15, "Gold/REIT": 5}
    return {"Equity index fund": 25, "Bond fund": 40, "Cash buffer": 30, "Gold/REIT": 5}


def project_goal(monthly_amount: float, annual_return_rate: float, years: int) -> float:
    months = max(int(years * 12), 1)
    monthly_rate = annual_return_rate / 12
    if monthly_rate == 0:
        return monthly_amount * months
    return monthly_amount * (((1 + monthly_rate) ** months - 1) / monthly_rate)
