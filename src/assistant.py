from __future__ import annotations

import re
from typing import Dict, Tuple

import joblib
import pandas as pd

from .bert_chat import predict_intent
from .config import MODEL_PATH, format_money
from .features import allocation_for_bucket, free_cash, profile_to_frame, project_goal
from .stock_analysis import STOCKS, StockProfile, find_stock_profile, stock_profiles

DISCLAIMER = "Educational estimate only. This is not financial advice."
INVALID_QUESTION_RESPONSE = (
    "Please ask a valid question related to stock market or investment."
)

DOMAIN_KEYWORDS = {
    "allocation",
    "asset",
    "best",
    "bond",
    "cash",
    "conservative",
    "debt",
    "emergency",
    "equity",
    "expense",
    "forecast",
    "free",
    "fund",
    "goal",
    "grow",
    "growth",
    "income",
    "invest",
    "investment",
    "lstm",
    "market",
    "micro",
    "money",
    "monthly",
    "nifty",
    "portfolio",
    "projection",
    "return",
    "risk",
    "safe",
    "savings",
    "sip",
    "stock",
    "stocks",
    "trend",
    "wealth",
}

STOCK_SYMBOLS = {symbol for symbol, _ in STOCKS}


def load_models(model_path=MODEL_PATH) -> dict:
    return joblib.load(model_path)


def predict_recommendation(
    profile: Dict[str, object], models: dict
) -> Dict[str, object]:
    frame = profile_to_frame(profile)
    amount = float(models["amount_model"].predict(frame)[0])
    bucket = str(models["bucket_model"].predict(frame)[0])
    available_cash = max(free_cash(profile), 0)
    amount = max(100, min(amount, available_cash * 0.75 if available_cash else 100))
    allocation = allocation_for_bucket(bucket)
    expected_return = {"Conservative": 0.045, "Balanced": 0.065, "Growth": 0.085}[
        bucket
    ]
    future_value = project_goal(
        amount, expected_return, int(profile["investment_horizon_years"])
    )

    return {
        "monthly_amount": round(amount, 2),
        "risk_bucket": bucket,
        "allocation": allocation,
        "available_cash": round(available_cash, 2),
        "expected_return": expected_return,
        "projected_value": round(future_value, 2),
    }


def build_summary(profile: Dict[str, object], recommendation: Dict[str, object]) -> str:
    amount = recommendation["monthly_amount"]
    bucket = recommendation["risk_bucket"]
    cash = recommendation["available_cash"]
    projection = recommendation["projected_value"]
    years = int(profile["investment_horizon_years"])  # type: ignore
    return (
        f"Based on your profile, a reasonable micro-investment estimate is {format_money(amount, 2)} per month. "
        f"Your risk style is {bucket}, with about {format_money(cash, 2)} available after expenses and debt. "
        f"At the model's assumed return, that monthly habit could grow to around {format_money(projection)} in {years} years. "  # type: ignore
        f"{DISCLAIMER}"
    )


def is_valid_domain_question(message: str) -> bool:
    words = set(re.findall(r"[a-z0-9]+", message.lower()))
    upper_words = {word.upper() for word in words}
    return any(keyword in words for keyword in DOMAIN_KEYWORDS) or bool(upper_words & STOCK_SYMBOLS)


def _extract_stock_symbols(message: str) -> list[str]:
    words = {word.upper() for word in re.findall(r"[a-z0-9]+", message.lower())}
    return sorted(words & STOCK_SYMBOLS)


def _stock_line(profile: StockProfile) -> str:
    return (
        f"{profile.symbol}: score {profile.score}, six-month return {profile.six_month_return_pct}%, "
        f"one-month momentum {profile.one_month_return_pct}%, volatility {profile.volatility_pct}%, "
        f"risk {profile.risk_label}"
    )


def _answer_stock_question(message: str, stock_data: pd.DataFrame | None) -> Tuple[str, str] | None:
    if stock_data is None:
        return (
            "stock",
            "Stock dataset is not loaded yet. Run `python scripts/generate_market_data.py` first. "
            f"{DISCLAIMER}",
        )

    text = message.lower()
    symbols = _extract_stock_symbols(message)
    profiles = stock_profiles(stock_data)
    if not profiles:
        return "stock", f"Stock dataset is empty or too small to analyze. {DISCLAIMER}"

    if len(symbols) >= 2 or "compare" in text or "versus" in text or " vs " in f" {text} ":
        chosen = [find_stock_profile(stock_data, symbol) for symbol in symbols]
        chosen = [profile for profile in chosen if profile is not None]
        if len(chosen) < 2:
            chosen = profiles[:2]
        leader = max(chosen, key=lambda profile: profile.score)
        lines = "; ".join(_stock_line(profile) for profile in chosen)
        return (
            "stock_compare",
            f"Comparison from the local dataset: {lines}. On the combined score, {leader.symbol} looks stronger. "
            f"{DISCLAIMER}",
        )

    if symbols:
        profile = find_stock_profile(stock_data, symbols[0])
        if profile is None:
            return "stock", f"I could not find {symbols[0]} in the local stock dataset. {DISCLAIMER}"
        if any(word in text for word in ["risk", "safe", "volatile", "volatility"]):
            return (
                "stock_risk",
                f"{profile.symbol} has {profile.risk_label.lower()} risk in this dataset: annualized volatility is "
                f"{profile.volatility_pct}% and max drawdown is {profile.max_drawdown_pct}%. {DISCLAIMER}",
            )
        if any(word in text for word in ["momentum", "trend", "moving"]):
            return (
                "stock_momentum",
                f"{profile.symbol} trend is {profile.trend_label.lower()}: one-month momentum is "
                f"{profile.one_month_return_pct}% and three-month return is {profile.three_month_return_pct}%. {DISCLAIMER}",
            )
        return (
            "stock_analysis",
            f"{_stock_line(profile)}. Latest synthetic price is INR {profile.latest_price:,.2f}, "
            f"three-month return is {profile.three_month_return_pct}%, and average volume is {profile.average_volume:,}. "
            f"{DISCLAIMER}",
        )

    if any(word in text for word in ["worst", "weak", "avoid", "lowest"]):
        weakest = sorted(profiles, key=lambda profile: profile.score)[:3]
        lines = "; ".join(_stock_line(profile) for profile in weakest)
        return "stock_weak", f"Weakest ranked stocks in the local dataset: {lines}. {DISCLAIMER}"

    if any(word in text for word in ["risk", "safe", "low risk", "stable"]):
        low_risk = sorted(profiles, key=lambda profile: (profile.volatility_pct, -profile.score))[:3]
        lines = "; ".join(_stock_line(profile) for profile in low_risk)
        return "stock_low_risk", f"Lower-volatility candidates from the dataset: {lines}. {DISCLAIMER}"

    if any(word in text for word in ["momentum", "trend", "moving"]):
        momentum = sorted(profiles, key=lambda profile: profile.one_month_return_pct, reverse=True)[:3]
        lines = "; ".join(_stock_line(profile) for profile in momentum)
        return "stock_momentum", f"Strongest one-month momentum stocks: {lines}. {DISCLAIMER}"

    top_count = 5 if "5" in text or "five" in text else 3
    leaders = profiles[:top_count]
    lines = "; ".join(_stock_line(profile) for profile in leaders)
    best = leaders[0]
    return (
        "stock_pick",
        f"Best ranked stock from the local dataset is {best.symbol}. Top {top_count}: {lines}. "
        "This ranking blends return, momentum, volatility, and drawdown. "
        f"{DISCLAIMER}",
    )


def answer_chat(
    message: str,
    profile: Dict[str, object],
    recommendation: Dict[str, object],
    bert_chat: dict | None = None,
    market_forecast: object | None = None,
    stock_picks: list | None = None,
    stock_data: pd.DataFrame | None = None,
) -> Tuple[str, str]:
    text = message.lower().strip()
    if not is_valid_domain_question(text):
        return "invalid", INVALID_QUESTION_RESPONSE

    intent = predict_intent(message, bert_chat) if bert_chat else ""

    stock_related = "stock" in text or bool(_extract_stock_symbols(message))
    if stock_related and not any(word in text for word in ["market forecast", "nifty", "lstm"]):
        stock_answer = _answer_stock_question(message, stock_data)
        if stock_answer:
            return stock_answer

    if intent == "allocation" or any(
        word in text for word in ["allocation", "portfolio", "split", "asset"]
    ):
        parts = [
            f"{name}: {percent}%"
            for name, percent in recommendation["allocation"].items()
        ]
        return (
            "allocation",
            "Suggested allocation: " + ", ".join(parts) + f". {DISCLAIMER}",
        )

    if intent == "risk" or any(
        word in text for word in ["risk", "safe", "aggressive", "conservative"]
    ):
        return (
            "risk",
            f"Your current risk bucket is {recommendation['risk_bucket']}. "
            "It is estimated from free cash flow, debt load, emergency fund, horizon, experience, and risk tolerance. "
            f"{DISCLAIMER}",
        )

    if intent == "market" or any(
        word in text for word in ["stock", "market", "lstm", "nifty", "trend"]
    ):
        if market_forecast:
            return (
                "market",
                f"The LSTM market model expects a {market_forecast.trend} next-day move of "
                f"{market_forecast.next_day_return_pct}% with {market_forecast.confidence.lower()} confidence. "
                "Use this as a risk signal, not a trading instruction. "
                f"{DISCLAIMER}",
            )
        return "market", f"The LSTM market forecast is not loaded yet. {DISCLAIMER}"

    if intent == "projection" or any(
        word in text for word in ["goal", "future", "grow", "projection", "worth"]
    ):
        return (
            "projection",
            f"Investing {format_money(recommendation['monthly_amount'], 2)} monthly for "
            f"{int(profile['investment_horizon_years'])} years projects to about "
            f"{format_money(recommendation['projected_value'])} using the local model's return assumption. {DISCLAIMER}",
        )

    if intent == "cashflow" or any(
        word in text for word in ["debt", "emergency", "expense", "cash"]
    ):
        return (
            "cashflow",
            f"Your estimated monthly cash after expenses and debt is {format_money(recommendation['available_cash'], 2)}. "
            "If your emergency fund is under 3 months or high-interest debt is heavy, reduce investing and build stability first. "
            f"{DISCLAIMER}",
        )

    if intent == "explanation" or any(
        word in text for word in ["why", "explain", "reason"]
    ):
        return (
            "explanation",
            "The profile model estimates your amount and risk bucket, the LSTM reads synthetic market time-series patterns, "
            "and the local BERT classifier understands your chat intent before a controlled response is generated. "
            f"{DISCLAIMER}",
        )

    if intent == "summary" or any(
        phrase in text for phrase in ["how much", "monthly amount", "recommendation"]
    ):
        return "summary", build_summary(profile, recommendation)

    return "invalid", INVALID_QUESTION_RESPONSE
