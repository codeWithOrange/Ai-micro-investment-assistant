# AI Micro-Investment Assistant

A complete local machine learning project for a micro-investment assistant. It can generate synthetic user data, train a recommendation model, and serve a Streamlit chatbot UI without using any external API.

## Features

- Synthetic financial profile generator
- ML training pipeline with preprocessing and metrics
- PyTorch LSTM model for synthetic Indian market time-series forecasting
- Local synthetic Indian stock universe ranking
- External NSE stock history fetch through Yahoo Finance chart API
- Feature engineering for returns, SMA/EMA, MACD, RSI, volatility, volume change, and next-day targets
- Tiny local BERT intent classifier for chatbot understanding
- Local chatbot assistant powered by rules plus trained model predictions
- Dynamic stock chatbot answers for best stock, top stocks, comparisons, momentum, and risk
- Streamlit UI for Indian rupee profile input, allocation view, goal projection, and chat
- No external API calls

## Project Structure

```text
ai_microinvestment_assistant/
  app.py
  requirements.txt
  README.md
  scripts/
    generate_data.py
    generate_market_data.py
    fetch_external_stock_data.py
    train_model.py
    train_lstm.py
    train_bert_chat.py
    smoke_test.py
  src/
    assistant.py
    bert_chat.py
    config.py
    data_generation.py
    external_data.py
    feature_engineering.py
    features.py
    market_lstm.py
    training.py
```

Generated files are written to:

```text
data/microinvestment_profiles.csv
data/synthetic_indian_market.csv
data/synthetic_indian_stocks.csv
data/external_indian_stocks.csv
data/engineered_indian_stocks.csv
artifacts/microinvestment_model.joblib
artifacts/market_lstm.pt
artifacts/bert_chat_intent.pt
artifacts/metrics.json
```

## Setup

```bash
cd ai_microinvestment_assistant
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run the ML Pipeline

```bash
python scripts/generate_data.py --rows 6000
python scripts/train_model.py
python scripts/generate_market_data.py --days 1600
python scripts/fetch_external_stock_data.py --range 2y
python scripts/train_lstm.py
python scripts/train_bert_chat.py
python scripts/smoke_test.py
```

## Launch the UI

```bash
streamlit run app.py
```

## Notes

This project is for education and prototyping only. It does not provide financial, legal, or tax advice. The datasets are synthetic and the recommendations are model-based estimates, not investment instructions. BERT is used locally for intent classification; response text is generated from controlled local templates.
