from __future__ import annotations

import re
from typing import Callable, Dict, Tuple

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
    "asset",
    "aum",
    "balance",
    "bank",
    "beginner",
    "benchmark",
    "broker",
    "budget",
    "buy",
    "cagr",
    "capital",
    "charges",
    "compound",
    "compounding",
    "corpus",
    "correction",
    "crash",
    "credit",
    "direct",
    "diversification",
    "diversify",
    "dividend",
    "elss",
    "emi",
    "etf",
    "expense",
    "expense ratio",
    "fd",
    "financial",
    "goal",
    "gold",
    "index",
    "inflation",
    "insurance",
    "intraday",
    "largecap",
    "liquid",
    "liquidity",
    "loan",
    "lumpsum",
    "midcap",
    "mutual",
    "nav",
    "nps",
    "ppf",
    "rebalance",
    "rebalancing",
    "regular",
    "retirement",
    "rupee",
    "sell",
    "smallcap",
    "stepup",
    "tax",
    "term",
    "trading",
    "ulip",
    "xirr",
    "allocation",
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
    "bachat",
    "nivesh",
    "paisa",
    "paise",
    "sip",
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


def _contains_any(text: str, terms: list[str]) -> bool:
    return any(term in text for term in terms)


def _debt_to_income_pct(profile: Dict[str, object]) -> float:
    income = max(float(profile["monthly_income"]), 1)
    return float(profile["debt_payment"]) / income * 100


def _savings_rate_pct(profile: Dict[str, object], recommendation: Dict[str, object]) -> float:
    income = max(float(profile["monthly_income"]), 1)
    return float(recommendation["available_cash"]) / income * 100


def _answer_goal_math(
    message: str,
    profile: Dict[str, object],
    recommendation: Dict[str, object],
) -> Tuple[str, str] | None:
    text = message.lower()
    if not _contains_any(text, ["how much", "kitna", "target", "goal", "corpus", "crore", "lakh"]):
        return None
    if not _contains_any(text, ["monthly", "sip", "invest", "nivesh", "save", "bachat"]):
        return None

    amount = float(recommendation["monthly_amount"])
    years = int(profile["investment_horizon_years"])
    projection = float(recommendation["projected_value"])
    goal = float(profile["savings_goal"])
    gap = goal - projection
    if gap <= 0:
        return (
            "goal_math",
            f"Your current suggested SIP of {format_money(amount, 2)} monthly is on track for the goal of "
            f"{format_money(goal)} over {years} years, based on the model projection of {format_money(projection)}. "
            f"{DISCLAIMER}",
        )
    rough_extra = gap / max(years * 12, 1)
    return (
        "goal_math",
        f"The current plan projects about {format_money(projection)} against your goal of {format_money(goal)}, "
        f"leaving a gap near {format_money(gap)}. A simple no-growth gap estimate is about "
        f"{format_money(rough_extra, 2)} extra per month; with market returns, the real required step-up may be lower. "
        f"{DISCLAIMER}",
    )


def _answer_profile_health(
    profile: Dict[str, object],
    recommendation: Dict[str, object],
) -> Tuple[str, str]:
    cash = float(recommendation["available_cash"])
    emergency_months = float(profile["emergency_fund_months"])
    debt_pct = _debt_to_income_pct(profile)
    savings_pct = _savings_rate_pct(profile, recommendation)
    actions = []
    if emergency_months < 3:
        actions.append("build emergency fund to at least 3-6 months before increasing risky assets")
    if debt_pct > 20:
        actions.append("reduce high-interest debt because debt payments are above 20% of income")
    if cash <= 0:
        actions.append("pause fresh investing until monthly cash flow turns positive")
    if not actions:
        actions.append("continue investing consistently and review allocation every 6-12 months")
    return (
        "financial_health",
        f"Profile health: free cash is {format_money(cash, 2)}, savings capacity is about {savings_pct:.1f}% of income, "
        f"debt payment is {debt_pct:.1f}% of income, and emergency fund is {emergency_months:g} months. "
        f"Priority: {actions[0]}. {DISCLAIMER}",
    )


def _domain_topic_answer(
    message: str,
    profile: Dict[str, object],
    recommendation: Dict[str, object],
) -> Tuple[str, str] | None:
    text = message.lower()
    allocation = recommendation["allocation"]
    monthly = format_money(recommendation["monthly_amount"], 2)

    goal_answer = _answer_goal_math(message, profile, recommendation)
    if goal_answer:
        return goal_answer

    topic_rules: list[tuple[str, list[str], Callable[[], str]]] = [
        (
            "sip",
            ["sip", "systematic investment", "monthly invest", "monthly nivesh"],
            lambda: (
                f"A SIP means investing a fixed amount regularly. For your profile, the model suggests {monthly} monthly. "
                "SIP works well for beginners because it automates discipline and averages entry price over market ups and downs. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "mutual_fund",
            ["mutual fund", "index fund", "etf", "nav", "expense ratio", "direct fund", "regular fund"],
            lambda: (
                "For micro-investing, low-cost diversified index funds or ETFs are usually simpler than picking many individual stocks. "
                "Prefer direct plans when available, compare expense ratio and tracking error, and avoid judging a fund only by last-year return. "
                f"Your current equity index allocation is {allocation.get('Equity index fund', 0)}%. {DISCLAIMER}"
            ),
        ),
        (
            "emergency_fund",
            ["emergency fund", "emergency", "liquid fund", "savings account", "cash buffer"],
            lambda: (
                f"You currently entered {float(profile['emergency_fund_months']):g} months of emergency fund. "
                "A practical target is 3-6 months of essential expenses in savings/liquid instruments before taking aggressive equity risk. "
                f"The model keeps {allocation.get('Cash buffer', 0)}% as cash buffer. {DISCLAIMER}"
            ),
        ),
        (
            "debt",
            ["debt", "loan", "emi", "credit card", "pay off", "repay"],
            lambda: (
                f"Your debt payment is {_debt_to_income_pct(profile):.1f}% of monthly income. "
                "If the debt is high-interest, repayment usually beats investing because the saved interest is a certain return. "
                "Keep only a small SIP until expensive debt and emergency fund are under control. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "diversification",
            ["diversify", "diversification", "concentrated", "portfolio", "sector"],
            lambda: (
                "Diversification means avoiding dependence on one stock, sector, or asset class. "
                f"Your suggested split is {', '.join(f'{name} {percent}%' for name, percent in allocation.items())}. "
                "This reduces single-company risk while still allowing long-term growth. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "tax",
            ["tax", "elss", "80c", "capital gain", "ltcg", "stcg"],
            lambda: (
                "Tax can change the final return: equity funds/stocks may have capital-gains tax, ELSS can help under 80C, "
                "and frequent selling can create avoidable tax events. This app does not calculate tax liability, so treat tax answers as planning notes. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "inflation",
            ["inflation", "real return", "purchasing power", "mehngai"],
            lambda: (
                "Inflation reduces purchasing power, so the important number is real return: investment return minus inflation. "
                "Cash is stable for emergencies, but long-term goals usually need some equity exposure to outrun inflation. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "compounding",
            ["compound", "compounding", "power of compounding", "cagr", "xirr"],
            lambda: (
                "Compounding means returns start earning returns. Time matters more than trying to perfectly time the market, "
                f"so a steady {monthly} habit over {int(profile['investment_horizon_years'])} years can become meaningful. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "rebalance",
            ["rebalance", "rebalancing", "review portfolio", "asset drift"],
            lambda: (
                "Rebalancing means bringing the portfolio back to its target split after markets move. "
                "For a small portfolio, reviewing every 6-12 months is enough; rebalance with new SIPs first to avoid unnecessary selling. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "lumpsum",
            ["lumpsum", "lump sum", "one time", "sip vs lumpsum"],
            lambda: (
                "SIP spreads entry risk and is easier for monthly income. Lumpsum can work for long horizons, but if the amount feels large, "
                "staggering it over 3-6 months can reduce regret from short-term volatility. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "beginner",
            ["beginner", "start", "new investor", "kaise start", "first investment"],
            lambda: (
                f"Beginner path: keep emergency money separate, start a simple SIP around {monthly}, use diversified low-cost funds first, "
                "avoid leveraged/intraday trades, and increase SIP when income rises. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "avoid",
            ["avoid", "mistake", "scam", "bad investment", "intraday", "f&o", "options", "trading"],
            lambda: (
                "Common mistakes: investing emergency money, chasing recent winners, using tips without understanding risk, overtrading, "
                "ignoring costs/taxes, and concentrating everything in one stock. For this app's micro-investment goal, consistency beats excitement. "
                f"{DISCLAIMER}"
            ),
        ),
        (
            "health",
            ["financial health", "am i ready", "ready to invest", "can i invest", "should i invest"],
            lambda: _answer_profile_health(profile, recommendation)[1],
        ),
    ]

    for intent, terms, response_factory in topic_rules:
        if _contains_any(text, terms):
            return intent, response_factory()

    if _contains_any(text, ["what should i do", "advice", "suggest", "guide", "plan", "roadmap"]):
        return (
            "domain_plan",
            f"Given your profile, start with {monthly} monthly, keep the risk bucket at {recommendation['risk_bucket']}, "
            f"follow the allocation split, and review after major changes in income, debt, emergency fund, or goal timeline. "
            "For stock-specific questions, ask about a symbol, comparison, momentum, risk, or top ranked stocks. "
            f"{DISCLAIMER}",
        )

    return None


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

    symbols = _extract_stock_symbols(message)
    stock_related = "stock" in text or bool(symbols)

    if not symbols:
        topic_answer = _domain_topic_answer(message, profile, recommendation)
        if topic_answer:
            return topic_answer

    if stock_related and not any(word in text for word in ["market forecast", "nifty", "lstm"]):
        stock_answer = _answer_stock_question(message, stock_data)
        if stock_answer:
            return stock_answer

    topic_answer = _domain_topic_answer(message, profile, recommendation)
    if topic_answer:
        return topic_answer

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
