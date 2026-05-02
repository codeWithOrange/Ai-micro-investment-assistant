from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

DATA_PATH = DATA_DIR / "microinvestment_profiles.csv"
MARKET_DATA_PATH = DATA_DIR / "synthetic_indian_market.csv"
STOCK_DATA_PATH = DATA_DIR / "synthetic_indian_stocks.csv"
EXTERNAL_STOCK_DATA_PATH = DATA_DIR / "external_indian_stocks.csv"
ENGINEERED_STOCK_DATA_PATH = DATA_DIR / "engineered_indian_stocks.csv"
STOCK_DATA_REFRESH_PATH = DATA_DIR / "stock_data_refresh.json"
MODEL_PATH = ARTIFACTS_DIR / "microinvestment_model.joblib"
LSTM_MODEL_PATH = ARTIFACTS_DIR / "market_lstm.pt"
BERT_CHAT_MODEL_PATH = ARTIFACTS_DIR / "bert_chat_intent.pt"
METRICS_PATH = ARTIFACTS_DIR / "metrics.json"

RISK_LABELS = ["Conservative", "Balanced", "Growth"]
CURRENCY_CODE = "INR"

FEATURE_COLUMNS = [
    "age",
    "monthly_income",
    "monthly_expenses",
    "emergency_fund_months",
    "debt_payment",
    "savings_goal",
    "risk_tolerance",
    "investment_experience",
    "income_stability",
    "investment_horizon_years",
]

CATEGORICAL_COLUMNS = [
    "risk_tolerance",
    "investment_experience",
    "income_stability",
]

NUMERIC_COLUMNS = [
    column for column in FEATURE_COLUMNS if column not in CATEGORICAL_COLUMNS
]


def format_money(amount: float, decimals: int = 0) -> str:
    return f"{CURRENCY_CODE} {amount:,.{decimals}f}"
