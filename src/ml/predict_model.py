# src/ml/predict_model.py

from __future__ import annotations

import pandas as pd
from catboost import CatBoostClassifier, Pool

from .config import MODEL_PATH, TEXT_COLS, CAT_COLS, NUM_COLS

# Load model once at import (fast for repeated calls)
model = CatBoostClassifier()
model.load_model(MODEL_PATH)


def _ensure_column(df: pd.DataFrame, col: str, default_value) -> pd.Series:
    """Return df[col] if exists else a default series of correct length."""
    if col in df.columns:
        return df[col]
    return pd.Series([default_value] * len(df))


def predict(issue_dict: dict) -> dict:
    """
    Predict priority for a single issue.
    Returns: { "priority": <label>, "confidence": <float> }
    """
    df = pd.DataFrame([issue_dict])

    # Ensure all required columns exist + proper types
    for c in TEXT_COLS:
        df[c] = _ensure_column(df, c, "").fillna("").astype(str)

    for c in CAT_COLS:
        df[c] = _ensure_column(df, c, "MISSING").fillna("MISSING").astype(str)

    for c in NUM_COLS:
        df[c] = pd.to_numeric(_ensure_column(df, c, 0), errors="coerce").fillna(0)

    feature_cols = TEXT_COLS + CAT_COLS + NUM_COLS

    pool = Pool(
        df[feature_cols],
        text_features=TEXT_COLS,
        cat_features=CAT_COLS
    )

    raw_pred = model.predict(pool)
    # raw_pred can be ["HIGH"] or [["HIGH"]], normalize safely
    pred_val = raw_pred[0]
    if isinstance(pred_val, (list, tuple)) and len(pred_val) > 0:
        pred_val = pred_val[0]

    proba = model.predict_proba(pool)[0]
    confidence = float(max(proba))

    return {
        "priority": str(pred_val),
        "confidence": confidence
    }