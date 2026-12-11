"""Predict careers for many profiles at once (cohorts, benchmarks)."""
import time

import pandas as pd

from .data import featurize, make_dataset
from .model_store import load_bundle
from .taxonomy import CAREER_PROFILES, EDUCATION, SKILLS

_LOOKUP = {s.lower(): c for c, syns in SKILLS.items() for s in syns + [c]}


def clean_skills(raw):
    """'py; K8s, cooking' or a list -> sorted standard skill names (unknown words are dropped)."""
    if isinstance(raw, str):
        raw = raw.replace(",", ";").split(";")
    found = {_LOOKUP.get(str(s).strip().lower()) for s in raw}
    found.discard(None)
    return sorted(found)


def predict_cohort(df):
    """df needs columns: skills (list), education, years_experience."""
    bundle = load_bundle()
    classes = bundle["encoder"].classes_
    proba = bundle["model"].predict_proba(featurize(df))
    out = df.copy()
    out["top_career"] = classes[proba.argmax(1)]
    out["confidence"] = proba.max(1).round(3)
    aligns, missings = [], []
    for skills, career in zip(df["skills"], out["top_career"]):
        core = CAREER_PROFILES[career]
        aligns.append(round(len([s for s in core if s in skills]) / len(core), 2))
        missings.append([s for s in core if s not in skills])
    out["skill_alignment"] = aligns
    out["missing_skills"] = missings
    return out


def cohort_from_csv(file):
    """CSV columns: skills (separated by ;), education, years_experience. Returns (df, skipped_rows)."""
    raw = pd.read_csv(file)
    raw.columns = [c.strip().lower() for c in raw.columns]
    missing = {"skills", "education", "years_experience"} - set(raw.columns)
    if missing:
        raise ValueError(f"CSV is missing columns: {sorted(missing)}")
    df = pd.DataFrame({
        "skills": raw["skills"].apply(clean_skills),
        "education": raw["education"].apply(lambda e: e if e in EDUCATION else "Bachelor's"),
        "years_experience": pd.to_numeric(raw["years_experience"], errors="coerce").fillna(0).clip(0, 60),
    })
    keep = df["skills"].apply(len) > 0
    return df[keep].reset_index(drop=True), int((~keep).sum())


def benchmark(n=1000):
    """Seconds needed to predict n profiles (spec goal: 1,000 profiles in under 4 minutes)."""
    df = make_dataset(n=n, seed=7)
    start = time.perf_counter()
    predict_cohort(df)
    return time.perf_counter() - start
