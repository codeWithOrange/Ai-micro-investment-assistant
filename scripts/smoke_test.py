from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.assistant import answer_chat, load_models, predict_recommendation
from src.bert_chat import load_bert_chat
from src.config import BERT_CHAT_MODEL_PATH, LSTM_MODEL_PATH, MARKET_DATA_PATH, STOCK_DATA_PATH
from src.market_lstm import forecast_next_day, load_lstm
from src.stock_analysis import load_stock_data, rank_stocks
import pandas as pd


def main() -> None:
    profile = {
        "age": 29,
        "monthly_income": 85000,
        "monthly_expenses": 52000,
        "emergency_fund_months": 4,
        "debt_payment": 5000,
        "savings_goal": 750000,
        "risk_tolerance": "medium",
        "investment_experience": "new",
        "income_stability": "stable",
        "investment_horizon_years": 10,
    }
    models = load_models()
    bert_chat = load_bert_chat() if BERT_CHAT_MODEL_PATH.exists() else None
    market_forecast = None
    if LSTM_MODEL_PATH.exists() and MARKET_DATA_PATH.exists():
        market_forecast = forecast_next_day(pd.read_csv(MARKET_DATA_PATH), load_lstm())
    stock_picks = rank_stocks(load_stock_data()) if STOCK_DATA_PATH.exists() else []
    stock_data = load_stock_data() if STOCK_DATA_PATH.exists() else None
    recommendation = predict_recommendation(profile, models)
    intent, response = answer_chat("What allocation should I use?", profile, recommendation, bert_chat=bert_chat)
    market_intent, market_response = answer_chat(
        "What is the stock market forecast?", profile, recommendation, bert_chat=bert_chat, market_forecast=market_forecast
    )
    stock_pick_intent, stock_pick_response = answer_chat(
        "Which is the best stock?",
        profile,
        recommendation,
        bert_chat=bert_chat,
        market_forecast=market_forecast,
        stock_picks=stock_picks,
        stock_data=stock_data,
    )
    compare_intent, compare_response = answer_chat(
        "Compare RELIANCE and TCS",
        profile,
        recommendation,
        bert_chat=bert_chat,
        market_forecast=market_forecast,
        stock_data=stock_data,
    )
    risk_intent, risk_response = answer_chat(
        "Is TCS risky?",
        profile,
        recommendation,
        bert_chat=bert_chat,
        market_forecast=market_forecast,
        stock_data=stock_data,
    )
    invalid_intent, invalid_response = answer_chat(
        "Who won the cricket match?", profile, recommendation, bert_chat=bert_chat, market_forecast=market_forecast
    )
    sip_intent, sip_response = answer_chat(
        "What is SIP and should a beginner start it?",
        profile,
        recommendation,
        bert_chat=bert_chat,
        market_forecast=market_forecast,
    )
    debt_intent, debt_response = answer_chat(
        "Should I pay debt or invest more?",
        profile,
        recommendation,
        bert_chat=bert_chat,
        market_forecast=market_forecast,
    )
    tax_intent, tax_response = answer_chat(
        "Tell me about tax on investment",
        profile,
        recommendation,
        bert_chat=bert_chat,
        market_forecast=market_forecast,
    )
    assert recommendation["monthly_amount"] > 0
    assert recommendation["risk_bucket"] in {"Conservative", "Balanced", "Growth"}
    assert intent == "allocation"
    assert "Suggested allocation" in response
    assert market_intent == "market"
    assert "LSTM" in market_response
    assert stock_pick_intent == "stock_pick"
    assert "Best ranked stock" in stock_pick_response
    assert compare_intent == "stock_compare"
    assert "Comparison" in compare_response
    assert risk_intent == "stock_risk"
    assert "volatility" in risk_response
    assert sip_intent == "sip"
    assert "fixed amount" in sip_response
    assert debt_intent == "debt"
    assert "debt payment" in debt_response
    assert tax_intent == "tax"
    assert "Tax" in tax_response
    assert invalid_intent == "invalid"
    assert "valid question" in invalid_response
    print("Smoke test passed")
    print(recommendation)


if __name__ == "__main__":
    main()
