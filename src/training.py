from __future__ import annotations

import json

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import (
    ARTIFACTS_DIR,
    CATEGORICAL_COLUMNS,
    DATA_PATH,
    FEATURE_COLUMNS,
    METRICS_PATH,
    MODEL_PATH,
    NUMERIC_COLUMNS,
)


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), NUMERIC_COLUMNS),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_COLUMNS),
        ]
    )


def train(data_path=DATA_PATH, model_path=MODEL_PATH, metrics_path=METRICS_PATH) -> dict:
    df = pd.read_csv(data_path)
    x = df[FEATURE_COLUMNS]
    y_amount = df["target_monthly_investment"]
    y_bucket = df["risk_bucket"]

    x_train, x_test, y_amount_train, y_amount_test, y_bucket_train, y_bucket_test = train_test_split(
        x,
        y_amount,
        y_bucket,
        test_size=0.2,
        random_state=42,
        stratify=y_bucket,
    )

    amount_model = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            ("model", RandomForestRegressor(n_estimators=220, random_state=42, min_samples_leaf=4)),
        ]
    )
    bucket_model = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            ("model", RandomForestClassifier(n_estimators=220, random_state=42, min_samples_leaf=3)),
        ]
    )

    amount_model.fit(x_train, y_amount_train)
    bucket_model.fit(x_train, y_bucket_train)

    amount_predictions = amount_model.predict(x_test)
    bucket_predictions = bucket_model.predict(x_test)

    metrics = {
        "rows": int(len(df)),
        "amount_mae": round(float(mean_absolute_error(y_amount_test, amount_predictions)), 2),
        "amount_r2": round(float(r2_score(y_amount_test, amount_predictions)), 4),
        "risk_bucket_accuracy": round(float(accuracy_score(y_bucket_test, bucket_predictions)), 4),
    }

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump({"amount_model": amount_model, "bucket_model": bucket_model, "metrics": metrics}, model_path)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics
