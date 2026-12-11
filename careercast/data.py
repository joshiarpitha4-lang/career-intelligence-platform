"""Synthetic career dataset + resume text generator (replace with real data later)."""
import random
import numpy as np
import pandas as pd
from .taxonomy import CAREER_PROFILES, SKILL_LIST, SKILLS, ROLES, EDUCATION


def make_dataset(n=3000, noise=0.30, seed=42) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        career = rng.choice(list(CAREER_PROFILES))
        core = CAREER_PROFILES[career]
        k = rng.randint(3, len(core))
        skills = set(rng.sample(core, k))
        # noise: skills from other careers (makes careers overlap)
        skills |= set(rng.sample(SKILL_LIST, rng.randint(0, 4)))
        if rng.random() < noise:  # drop some core skills -> harder
            skills -= set(rng.sample(sorted(skills), min(2, len(skills) - 1)))
        rows.append({
            "skills": sorted(skills),
            "education": rng.choice(list(EDUCATION)),
            "years_experience": round(rng.uniform(0, 12), 1),
            "career": career,
        })
    return pd.DataFrame(rows)


def make_resume_text(skills, role, edu, years, rng=None) -> str:
    """Render a resume with a random synonym per skill; used to test the parser."""
    rng = rng or random
    sk = ", ".join(rng.choice(SKILLS[s]).title() if len(SKILLS[s][0]) > 3 else rng.choice(SKILLS[s]) for s in skills)
    return (f"Experience: {rng.choice(ROLES[role])} with {years} years of experience.\n"
            f"Skills: {sk}.\nEducation: {rng.choice(EDUCATION[edu])} in Computer Science, "
            f"Stanford University, 2015-2019.")


def featurize(df: pd.DataFrame):
    X = np.zeros((len(df), len(SKILL_LIST) + 1 + len(EDUCATION)))
    idx = {s: i for i, s in enumerate(SKILL_LIST)}
    edus = list(EDUCATION)
    for r, row in enumerate(df.itertuples()):
        for s in row.skills:
            X[r, idx[s]] = 1
        X[r, len(SKILL_LIST)] = min(row.years_experience, 15) / 15
        X[r, len(SKILL_LIST) + 1 + edus.index(row.education)] = 1
    return X
