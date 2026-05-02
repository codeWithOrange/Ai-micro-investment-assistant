from __future__ import annotations

import json
from datetime import datetime

import pandas as pd
import streamlit as st

from src.assistant import answer_chat, build_summary, load_models, predict_recommendation
from src.bert_chat import load_bert_chat
from src.config import BERT_CHAT_MODEL_PATH, DATA_PATH, ENGINEERED_STOCK_DATA_PATH, EXTERNAL_STOCK_DATA_PATH, LSTM_MODEL_PATH, MARKET_DATA_PATH, METRICS_PATH, MODEL_PATH, STOCK_DATA_PATH, STOCK_DATA_REFRESH_PATH, format_money
from src.external_data import fetch_indian_stock_universe
from src.feature_engineering import engineer_stock_features
from src.market_lstm import forecast_next_day, load_lstm
from src.stock_analysis import load_stock_data, rank_stocks, stock_profiles


st.set_page_config(page_title="AI Micro-Investment Assistant", page_icon="AI", layout="wide")


@st.cache_resource
def cached_models():
    return load_models()


@st.cache_resource
def cached_lstm():
    return load_lstm()


@st.cache_resource
def cached_bert_chat():
    return load_bert_chat()


def model_ready() -> bool:
    return MODEL_PATH.exists()


def refresh_live_stock_data(range_value: str = "2y", interval: str = "1d") -> dict:
    raw = fetch_indian_stock_universe(range_value=range_value, interval=interval)
    engineered = engineer_stock_features(raw)
    raw.to_csv(EXTERNAL_STOCK_DATA_PATH, index=False)
    engineered.to_csv(ENGINEERED_STOCK_DATA_PATH, index=False)

    refreshed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    metadata = {
        "refreshed_at": refreshed_at,
        "source": "Yahoo Finance chart API",
        "range": range_value,
        "interval": interval,
        "raw_rows": int(len(raw)),
        "engineered_rows": int(len(engineered)),
        "symbols": int(raw["symbol"].nunique()),
    }
    STOCK_DATA_REFRESH_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8")) if METRICS_PATH.exists() else {}
    metrics.update(
        {
            "external_stock_rows": metadata["raw_rows"],
            "engineered_stock_rows": metadata["engineered_rows"],
            "external_stock_symbols": metadata["symbols"],
            "engineered_feature_columns": int(len(engineered.columns)),
            "stock_data_last_refresh": refreshed_at,
        }
    )
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metadata


def short_refresh_error(exc: Exception) -> str:
    message = str(exc)
    if "Unable to connect to proxy" in message or "target machine actively refused" in message:
        return (
            "Live refresh is blocked by the current network/proxy environment. "
            "The app will continue using the last saved stock dataset."
        )
    if "No external stock data could be fetched" in message:
        return (
            "No live stock data could be fetched right now. "
            "Please check internet access or try again later."
        )
    return f"Could not refresh live stock data: {message[:240]}"


st.title("AI Micro-Investment Assistant")
st.caption("Local ML recommendations with optional live stock-data refresh from Yahoo Finance chart API.")

if not model_ready():
    st.error("Model artifact not found. Run `python scripts/generate_data.py` and `python scripts/train_model.py` first.")
    st.stop()

models = cached_models()
lstm_checkpoint = cached_lstm() if LSTM_MODEL_PATH.exists() else None
bert_chat = cached_bert_chat() if BERT_CHAT_MODEL_PATH.exists() else None
market_df = pd.read_csv(MARKET_DATA_PATH) if MARKET_DATA_PATH.exists() else None
market_forecast = forecast_next_day(market_df, lstm_checkpoint) if lstm_checkpoint and market_df is not None else None

with st.sidebar.expander("Live stock data", expanded=False):
    st.write("Refresh the latest available NSE stock history and rebuild engineered features.")
    refresh_range = st.selectbox("History range", ["6mo", "1y", "2y", "5y"], index=2)
    refresh_interval = st.selectbox("Interval", ["1d", "1wk"], index=0)
    if STOCK_DATA_REFRESH_PATH.exists():
        refresh_meta = json.loads(STOCK_DATA_REFRESH_PATH.read_text(encoding="utf-8"))
        st.caption(f"Last refresh: {refresh_meta.get('refreshed_at', 'Unknown')}")
    else:
        st.caption("Last refresh: not available")

    if st.button("Refresh live stock data", type="primary"):
        with st.spinner("Fetching latest stock data and rebuilding features..."):
            try:
                metadata = refresh_live_stock_data(refresh_range, refresh_interval)
                st.success(
                    f"Updated {metadata['symbols']} symbols, {metadata['engineered_rows']} engineered rows."
                )
                st.rerun()
            except Exception as exc:
                st.warning(short_refresh_error(exc))
                if ENGINEERED_STOCK_DATA_PATH.exists():
                    st.info("Using cached engineered stock data for ranking and chatbot answers.")

stock_source_path = ENGINEERED_STOCK_DATA_PATH if ENGINEERED_STOCK_DATA_PATH.exists() else STOCK_DATA_PATH
stock_df = load_stock_data(stock_source_path) if stock_source_path.exists() else None
stock_picks = rank_stocks(stock_df) if stock_df is not None else []
stock_profile_rows = stock_profiles(stock_df) if stock_df is not None else []

with st.sidebar:
    st.header("Profile")
    age = st.slider("Age", 18, 70, 29)
    monthly_income = st.number_input("Monthly income (INR)", min_value=5000.0, max_value=1000000.0, value=85000.0, step=1000.0)
    monthly_expenses = st.number_input("Monthly expenses (INR)", min_value=1000.0, max_value=1000000.0, value=52000.0, step=1000.0)
    debt_payment = st.number_input("Monthly debt payment (INR)", min_value=0.0, max_value=500000.0, value=5000.0, step=500.0)
    emergency_fund_months = st.slider("Emergency fund in months", 0.0, 12.0, 4.0, 0.5)
    savings_goal = st.number_input("Savings goal (INR)", min_value=10000.0, max_value=20000000.0, value=750000.0, step=10000.0)
    investment_horizon_years = st.slider("Investment horizon in years", 1, 30, 10)
    risk_tolerance = st.selectbox("Risk tolerance", ["low", "medium", "high"], index=1)
    investment_experience = st.selectbox("Investment experience", ["new", "some", "experienced"], index=0)
    income_stability = st.selectbox("Income stability", ["variable", "stable", "very_stable"], index=1)

profile = {
    "age": age,
    "monthly_income": monthly_income,
    "monthly_expenses": monthly_expenses,
    "emergency_fund_months": emergency_fund_months,
    "debt_payment": debt_payment,
    "savings_goal": savings_goal,
    "risk_tolerance": risk_tolerance,
    "investment_experience": investment_experience,
    "income_stability": income_stability,
    "investment_horizon_years": investment_horizon_years,
}

recommendation = predict_recommendation(profile, models)

metric_cols = st.columns(4)
metric_cols[0].metric("Monthly micro-investment", format_money(recommendation["monthly_amount"], 2))
metric_cols[1].metric("Risk bucket", recommendation["risk_bucket"])
metric_cols[2].metric("Free cash", format_money(recommendation["available_cash"], 2))
metric_cols[3].metric("Projected value", format_money(recommendation["projected_value"]))

left, right = st.columns([1.15, 0.85])

with left:
    st.subheader("Recommendation")
    st.write(build_summary(profile, recommendation))

    allocation_df = pd.DataFrame(
        {
            "Asset": list(recommendation["allocation"].keys()),
            "Percent": list(recommendation["allocation"].values()),
        }
    )
    st.bar_chart(allocation_df, x="Asset", y="Percent", height=260)

    st.subheader("Model Training Metrics")
    if METRICS_PATH.exists():
        metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
        st.json(metrics)
    else:
        st.info("Metrics file is not available yet.")

    st.subheader("LSTM Market Signal")
    if market_forecast and market_df is not None:
        market_cols = st.columns(3)
        market_cols[0].metric("Next-day return", f"{market_forecast.next_day_return_pct}%")
        market_cols[1].metric("Trend", market_forecast.trend)
        market_cols[2].metric("Confidence", market_forecast.confidence)
        chart_df = market_df[["date", "close"]].tail(180).set_index("date")
        st.line_chart(chart_df, height=220)
    else:
        st.info("Run `python scripts/generate_market_data.py` and `python scripts/train_lstm.py` to enable LSTM market forecasting.")

    st.subheader("Best Stocks From Dataset")
    if stock_profile_rows:
        source_caption = f"Source: {stock_source_path.name}"
        if STOCK_DATA_REFRESH_PATH.exists() and stock_source_path == ENGINEERED_STOCK_DATA_PATH:
            refresh_meta = json.loads(STOCK_DATA_REFRESH_PATH.read_text(encoding="utf-8"))
            source_caption += f" | Last refresh: {refresh_meta.get('refreshed_at', 'Unknown')}"
        st.caption(source_caption)
        st.dataframe(
            pd.DataFrame([profile.__dict__ for profile in stock_profile_rows]),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Run `python scripts/fetch_external_stock_data.py` or `python scripts/generate_market_data.py` to enable stock ranking.")

with right:
    st.subheader("Local Chatbot")
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Ask about amount, risk, allocation, cash flow, projection, SIP, mutual funds, debt, tax, compounding, market trend, or stocks from the latest dataset."}
        ]

    st.caption("Try: `What is SIP?`, `Should I pay debt or invest?`, `How does compounding work?`, `Compare RELIANCE and TCS`, `Top 5 stocks`, `Analyze HDFCBANK`.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("Ask your micro-investment assistant")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing your question..."):
                _, response = answer_chat(
                    prompt,
                    profile,
                    recommendation,
                    bert_chat=bert_chat,
                    market_forecast=market_forecast,
                    stock_picks=stock_picks,
                    stock_data=stock_df,
                )
            st.write(response)

        st.session_state.messages.append({"role": "assistant", "content": response})

st.divider()
st.caption(
    "Educational prototype only. Stock data may come from Yahoo Finance chart API when fetched. Output is not financial, legal, or tax advice."
)

with st.expander("Preview generated training data"):
    if DATA_PATH.exists():
        st.dataframe(pd.read_csv(DATA_PATH).head(25), use_container_width=True)
    else:
        st.info("Generate data first to preview it here.")
