"""Log the best model to MLflow and register it (versioned model registry)."""
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

from .data import featurize, make_dataset
from .model_store import load_bundle

NAME = "CareerCast_Recommender"


def main():
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("careercast")
    bundle = load_bundle()
    df = make_dataset(n=4000)
    X, y = featurize(df), bundle["encoder"].transform(df["career"])
    _, Xte, _, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    f1 = f1_score(yte, bundle["model"].predict(Xte), average="macro")
    with mlflow.start_run():
        mlflow.log_param("model_type", type(bundle["model"]).__name__)
        mlflow.log_metric("macro_f1", f1)
        try:
            mlflow.sklearn.log_model(bundle["model"], name="model", registered_model_name=NAME, serialization_format="cloudpickle")
        except TypeError:
            mlflow.sklearn.log_model(bundle["model"], artifact_path="model", registered_model_name=NAME, serialization_format="cloudpickle")
    try:
        client = MlflowClient()
        latest = max(int(v.version) for v in client.search_model_versions(f"name='{NAME}'"))
        client.set_registered_model_alias(NAME, "production", str(latest))
    except Exception as e:
        print("Could not set alias:", e)
    print(f"Registered {NAME} | macro F1 = {f1:.3f}")
    print("See it: python -m mlflow ui --backend-store-uri sqlite:///mlflow.db  (open http://127.0.0.1:5000)")


if __name__ == "__main__":
    main()
