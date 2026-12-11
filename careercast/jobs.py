"""Sample (made-up) job postings and matching. Real job feeds are not connected."""
import random

from .recommend import predict
from .taxonomy import CAREER_PROFILES

COMPANIES = ["Northwind Analytics", "BlueRiver Tech", "Asha Labs", "Kiran Systems", "Orbit Software",
             "GreenLeaf Data", "Zenith Cloud", "Pixel Forge", "Lotus Digital", "Quantum Bridge",
             "Sunrise Products", "Meridian AI"]
LOCATIONS = ["Bengaluru", "Hyderabad", "Pune", "Mumbai", "Chennai", "Remote"]
LEVELS = [("Junior", 0, 2), ("Mid-level", 2, 5), ("Senior", 5, 10)]
TITLES = {
    "Data Scientist": ["Data Scientist", "Applied Data Scientist"],
    "Software Engineer": ["Software Engineer", "Software Developer"],
    "Backend Developer": ["Backend Developer", "Backend Engineer"],
    "ML Engineer": ["ML Engineer", "Machine Learning Engineer"],
    "Business Analyst": ["Business Analyst", "Business Systems Analyst"],
    "Product Manager": ["Product Manager", "Associate Product Manager"],
}
STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected"]


def _make():
    rng = random.Random(2026)
    jobs, n = [], 1
    for career, core in CAREER_PROFILES.items():
        for _ in range(7):
            level, lo, hi = rng.choice(LEVELS)
            req = rng.sample(core, rng.randint(max(3, len(core) - 3), len(core)))
            jobs.append({
                "id": f"J{n:03d}", "career": career, "company": rng.choice(COMPANIES),
                "title": f"{level} {rng.choice(TITLES[career])}", "location": rng.choice(LOCATIONS),
                "min_years": lo, "max_years": hi, "skills": sorted(req),
            })
            n += 1
    return jobs


JOBS = _make()
JOB_BY_ID = {j["id"]: j for j in JOBS}


def match_jobs(skills, education, years, top=10, location=None):
    """Score = 60% skill match + 40% model probability for the job's career (x0.85 if experience is low)."""
    probs = predict(skills, education, years)["probabilities"]
    out = []
    for job in JOBS:
        if location and job["location"] != location:
            continue
        have = [s for s in job["skills"] if s in skills]
        skill_match = len(have) / len(job["skills"])
        score = 0.6 * skill_match + 0.4 * probs.get(job["career"], 0.0)
        low_exp = years < job["min_years"] - 1
        if low_exp:
            score *= 0.85
        out.append({**job, "score": round(score, 3), "skill_match": round(skill_match, 2),
                    "missing": [s for s in job["skills"] if s not in skills], "low_experience": low_exp})
    out.sort(key=lambda r: r["score"], reverse=True)
    return out[:top]
