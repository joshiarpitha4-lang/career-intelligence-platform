"""Baseline Logistic Regression + initial prediction report."""
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from .data import make_dataset, featurize


def main():
    df = make_dataset()
    X, y = featurize(df), df["career"].values
    y = y.astype(str).to_numpy()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    clf = LogisticRegression(max_iter=2000, C=1.0).fit(Xtr, ytr)
    proba = clf.predict_proba(Xte)
    pred = clf.classes_[proba.argmax(1)]
    top1 = (pred == yte).mean()
    top3 = np.mean([yt in clf.classes_[np.argsort(-p)[:3]] for p, yt in zip(proba, yte)])
    coverage = (proba.max(1) >= 0.4).mean()  # share of users with a confident prediction
    rep = classification_report(yte, pred)
    text = (f"# Baseline Report (Logistic Regression)\n\n- Top-1 accuracy: {top1:.1%} (target >= 65%)\n"
            f"- Top-3 accuracy: {top3:.1%}\n- Coverage (confidence >= 0.4): {coverage:.1%}\n\n```\n{rep}\n```\n")
    open("reports/baseline_report.md", "w").write(text)
    joblib.dump(clf, "reports/baseline_lr.joblib")
    print(text)


if __name__ == "__main__":
    main()
