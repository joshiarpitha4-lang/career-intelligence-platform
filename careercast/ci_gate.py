"""Accuracy gate for CI: fail (exit code 1) if macro F1 is below the threshold."""
import sys

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from .data import featurize, make_dataset

THRESHOLD = 0.78


def evaluate():
    df = make_dataset(n=4000)
    X = featurize(df)
    y = LabelEncoder().fit_transform(df["career"])
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    model = RandomForestClassifier(n_estimators=100, max_depth=16, random_state=42, n_jobs=-1).fit(Xtr, ytr)
    return f1_score(yte, model.predict(Xte), average="macro")


if __name__ == "__main__":
    f1 = evaluate()
    print(f"macro F1 = {f1:.3f} (gate: >= {THRESHOLD})")
    if f1 < THRESHOLD:
        print("FAILED: accuracy gate not met")
        sys.exit(1)
    print("PASSED")
