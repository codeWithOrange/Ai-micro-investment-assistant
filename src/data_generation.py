from __future__ import annotations

import numpy as np
import pandas as pd


def _clip(values: np.ndarray, low: float, high: float) -> np.ndarray:
    return np.clip(values, low, high)


def generate_microinvestment_data(rows: int = 6000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    age = rng.integers(18, 66, rows)
    monthly_income = _clip(rng.lognormal(mean=11.05, sigma=0.5, size=rows), 12000, 350000)
    expense_ratio = _clip(rng.normal(0.63, 0.16, rows), 0.28, 0.96)
    monthly_expenses = monthly_income * expense_ratio
    debt_payment = monthly_income * _clip(rng.beta(1.4, 6.5, rows), 0, 0.45)
    emergency_fund_months = _clip(rng.gamma(shape=2.2, scale=1.6, size=rows), 0, 12)
    savings_goal = _clip(rng.lognormal(mean=13.4, sigma=0.78, size=rows), 50000, 8000000)
    horizon = rng.integers(1, 31, rows)

    risk_tolerance = rng.choice(
        ["low", "medium", "high"],
        size=rows,
        p=[0.32, 0.46, 0.22],
    )
    experience = rng.choice(
        ["new", "some", "experienced"],
        size=rows,
        p=[0.48, 0.36, 0.16],
    )
    income_stability = rng.choice(
        ["variable", "stable", "very_stable"],
        size=rows,
        p=[0.28, 0.50, 0.22],
    )

    free_cash = monthly_income - monthly_expenses - debt_payment
    free_cash_ratio = free_cash / monthly_income

    risk_factor = pd.Series(risk_tolerance).map({"low": 0.75, "medium": 1.0, "high": 1.22}).to_numpy()
    stability_factor = pd.Series(income_stability).map({"variable": 0.78, "stable": 1.0, "very_stable": 1.12}).to_numpy()
    experience_factor = pd.Series(experience).map({"new": 0.86, "some": 1.0, "experienced": 1.10}).to_numpy()
    emergency_penalty = np.where(emergency_fund_months < 3, 0.62, np.where(emergency_fund_months < 6, 0.84, 1.0))
    debt_penalty = _clip(1 - (debt_payment / monthly_income) * 1.4, 0.45, 1.0)

    raw_amount = free_cash * 0.38 * risk_factor * stability_factor * experience_factor * emergency_penalty * debt_penalty
    target_monthly_investment = _clip(raw_amount + rng.normal(0, 900, rows), 100, 100000)
    target_monthly_investment = np.minimum(target_monthly_investment, np.maximum(free_cash * 0.75, 100))

    risk_score = (
        free_cash_ratio * 45
        + horizon * 1.2
        + (risk_factor - 0.7) * 35
        + (emergency_fund_months >= 6) * 8
        - (debt_payment / monthly_income) * 35
        + rng.normal(0, 5, rows)
    )
    risk_bucket = pd.cut(
        risk_score,
        bins=[-100, 38, 63, 200],
        labels=["Conservative", "Balanced", "Growth"],
    ).astype(str)

    return pd.DataFrame(
        {
            "age": age,
            "monthly_income": monthly_income.round(2),
            "monthly_expenses": monthly_expenses.round(2),
            "emergency_fund_months": emergency_fund_months.round(1),
            "debt_payment": debt_payment.round(2),
            "savings_goal": savings_goal.round(2),
            "risk_tolerance": risk_tolerance,
            "investment_experience": experience,
            "income_stability": income_stability,
            "investment_horizon_years": horizon,
            "target_monthly_investment": target_monthly_investment.round(2),
            "risk_bucket": risk_bucket,
        }
    )
