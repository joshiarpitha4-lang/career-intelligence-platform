"""Predict the best career and rank Top-K careers with confidence and skill alignment."""
import pandas as pd

from .data import featurize
from .model_store import load_bundle
from .taxonomy import CAREER_PROFILES


def _probs(skills, education, years):
    bundle = load_bundle()
    df = pd.DataFrame([{"skills": list(skills), "education": education, "years_experience": years}])
    return bundle["encoder"].classes_, bundle["model"].predict_proba(featurize(df))[0]


def predict(skills, education="Bachelor's", years=0.0):
    classes, proba = _probs(skills, education, years)
    order = proba.argsort()[::-1]
    top = classes[order[0]]
    return {
        "prediction": top,
        "probability": round(float(proba[order[0]]), 3),
        "probabilities": {classes[i]: round(float(proba[i]), 3) for i in order},
        "top_skills": [s for s in CAREER_PROFILES[top] if s in skills][:3],
    }


def recommend(skills, education="Bachelor's", years=0.0, k=5):
    classes, proba = _probs(skills, education, years)
    out = []
    for i in proba.argsort()[::-1][:k]:
        career = classes[i]
        core = CAREER_PROFILES[career]
        have = [s for s in core if s in skills]
        out.append({
            "career": career,
            "confidence": round(float(proba[i]), 3),
            "skill_alignment": round(len(have) / len(core), 2),
            "missing_skills": [s for s in core if s not in skills],
        })
    return out


if __name__ == "__main__":
    for r in recommend(["Python", "SQL", "PyTorch", "Machine Learning"], years=2):
        print(r)
