"""Loads the best saved model. If none exists yet, trains a quick Random Forest."""
import os
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

from .data import featurize, make_dataset

MODEL_PATH = os.environ.get("CAREERCAST_MODEL", "reports/best_model.joblib")
_cache = {}


def train_quick(path=MODEL_PATH):
    df = make_dataset(n=3000)
    enc = LabelEncoder()
    y = enc.fit_transform(df["career"])
    model = RandomForestClassifier(n_estimators=200, max_depth=16, random_state=42, n_jobs=-1)
    model.fit(featurize(df), y)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "encoder": enc}, path)


def load_bundle():
    p = Path(MODEL_PATH)
    if not p.exists():
        train_quick(MODEL_PATH)
    mtime = p.stat().st_mtime
    if _cache.get("mtime") != mtime:
        _cache["bundle"] = joblib.load(p)
        _cache["mtime"] = mtime
    return _cache["bundle"]
