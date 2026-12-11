"""Milestone 2: Random Forest + XGBoost with cross-validated tuning, compared to the LR baseline."""
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.preprocessing import LabelEncoder
from .data import make_dataset, featurize

try:
    from xgboost import XGBClassifier
except ImportError:
    XGBClassifier = None


def topk_recall(proba, y, k=5):
    return float(np.mean([t in np.argsort(-p)[:k] for p, t in zip(proba, y)]))


def main():
    df = make_dataset(n=4000)
    X = featurize(df)
    enc = LabelEncoder()
    y = enc.fit_transform(df["career"])
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    candidates = {
        "Logistic Regression": (LogisticRegression(max_iter=2000), {"C": [0.1, 1, 10]}),
        "Random Forest": (RandomForestClassifier(random_state=42),
                          {"n_estimators": [100, 300], "max_depth": [8, 16, None]}),
    }
    if XGBClassifier:
        candidates["XGBoost"] = (XGBClassifier(eval_metric="mlogloss", random_state=42),
                                 {"n_estimators": [100, 300], "max_depth": [3, 6], "learning_rate": [0.05, 0.1]})
    else:
        print("xgboost not installed -> skipping (pip install xgboost)")

    results, best = {}, (None, -1)
    for name, (model, grid) in candidates.items():
        gs = GridSearchCV(model, grid, cv=5, scoring="f1_macro", n_jobs=-1).fit(Xtr, ytr)
        proba = gs.predict_proba(Xte)
        f1 = f1_score(yte, proba.argmax(1), average="macro")
        results[name] = (f1, topk_recall(proba, yte, 5), gs.best_params_)
        print(f"{name}: macro F1={f1:.3f}  Top-5 recall={results[name][1]:.3f}  best={gs.best_params_}")
        if f1 > best[1]:
            best = (gs.best_estimator_, f1)

    joblib.dump({"model": best[0], "encoder": enc, "f1": best[1]}, "reports/best_model.joblib")
    lines = ["# Model Comparison (macro F1, target >= 0.80)\n", "| Model | Macro F1 | Top-5 Recall | Best params |", "|---|---|---|---|"]
    lines += [f"| {n} | {f:.3f} | {t:.3f} | {p} |" for n, (f, t, p) in results.items()]
    open("reports/model_comparison.md", "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
