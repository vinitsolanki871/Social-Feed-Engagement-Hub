import numpy as np
import pandas as pd
import joblib
import os
from functools import lru_cache
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import MinMaxScaler
from queries import get_ml_training_data

MODEL_PATH  = "engagement_model.pkl"
SCALER_PATH = "engagement_scaler.pkl"
FEATURES    = ["post_length", "hashtag_count", "likes", "comments", "shares", "post_hour", "post_dow"]

def _compute_engagement(df):
    raw = df["likes"] * 1.0 + df["comments"] * 2.0 + df["shares"] * 3.0
    mn, mx = raw.min(), raw.max()
    if mx == mn:
        return pd.Series([50.0] * len(df))
    return ((raw - mn) / (mx - mn) * 100).clip(0, 100)

def train_model():
    df = get_ml_training_data()
    df["engagement_score"] = _compute_engagement(df)

    X = df[FEATURES].fillna(0).values
    y = df["engagement_score"].values

    scaler  = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

    rf = RandomForestRegressor(n_estimators=150, max_depth=10, random_state=42)
    gb = GradientBoostingRegressor(n_estimators=150, learning_rate=0.08, max_depth=5, random_state=42)

    rf.fit(X_train, y_train)
    gb.fit(X_train, y_train)

    rf_pred = rf.predict(X_test)
    gb_pred = gb.predict(X_test)

    # Pick best model
    best = rf if r2_score(y_test, rf_pred) >= r2_score(y_test, gb_pred) else gb

    metrics = {
        "rf":  {"r2": round(r2_score(y_test, rf_pred), 3), "mae": round(mean_absolute_error(y_test, rf_pred), 3)},
        "gb":  {"r2": round(r2_score(y_test, gb_pred), 3), "mae": round(mean_absolute_error(y_test, gb_pred), 3)},
        "best": "RandomForest" if best is rf else "GradientBoosting",
        "cv_r2": round(cross_val_score(best, X_scaled, y, cv=5, scoring="r2").mean(), 3),
    }

    joblib.dump(best,   MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    joblib.dump({"rf": rf, "gb": gb, "metrics": metrics, "scaler": scaler}, "model_comparison.pkl")
    load_model.cache_clear()
    return metrics

@lru_cache(maxsize=1)
def load_model():
    if not os.path.exists(MODEL_PATH):
        train_model()
    return joblib.load(MODEL_PATH), joblib.load(SCALER_PATH)

def predict_engagement(post_length, hashtag_count, likes, comments, shares, post_hour=12, post_dow=2):
    model, scaler = load_model()
    X = np.array([[post_length, hashtag_count, likes, comments, shares, post_hour, post_dow]], dtype=float)
    score = float(np.clip(model.predict(scaler.transform(X))[0], 0, 100))
    return round(score, 2)

def get_feature_importance():
    model, _ = load_model()
    imp = model.feature_importances_ if hasattr(model, "feature_importances_") else np.ones(len(FEATURES))
    return dict(zip(FEATURES, imp.round(4)))

def get_model_comparison():
    path = "model_comparison.pkl"
    if not os.path.exists(path):
        train_model()
    return joblib.load(path)["metrics"]
