"""Data quality check: skill list, careers and the generated dataset. Used by pre-commit and CI."""
import sys

from .data import make_dataset
from .taxonomy import CAREER_PROFILES, SKILLS


def run_checks():
    problems = []
    seen = {}
    for canon, syns in SKILLS.items():
        for s in syns:
            if s != s.lower():
                problems.append(f"Synonym '{s}' must be lowercase")
            if s in seen and seen[s] != canon:
                problems.append(f"Synonym '{s}' is used by both {seen[s]} and {canon}")
            seen[s] = canon
    for career, core in CAREER_PROFILES.items():
        if len(core) != len(set(core)):
            problems.append(f"{career} has repeated core skills")
        if len(core) < 3:
            problems.append(f"{career} needs at least 3 core skills")
        for s in core:
            if s not in SKILLS:
                problems.append(f"{career} uses unknown skill '{s}'")
    df = make_dataset(n=1000, seed=1)
    if df.isnull().any().any():
        problems.append("Dataset has missing values")
    if not df["years_experience"].between(0, 60).all():
        problems.append("years_experience is outside 0-60")
    unknown = {s for sk in df["skills"] for s in sk} - set(SKILLS)
    if unknown:
        problems.append(f"Dataset has unknown skills: {sorted(unknown)}")
    if df["skills"].apply(len).min() < 1:
        problems.append("Some rows have no skills")
    if df["career"].value_counts(normalize=True).min() < 0.05:
        problems.append("A career has less than 5% of the rows (dataset is unbalanced)")
    from .certs import CERTS
    from .resources import links_for
    from .interview import QUESTIONS
    from .jobs import JOBS
    for skill in SKILLS:
        if not links_for(skill):
            problems.append(f"No learning links for {skill}")
    for job in JOBS:
        for sk in job["skills"]:
            if sk not in SKILLS:
                problems.append(f"Job {job['id']} uses unknown skill '{sk}'")
    if len({j["id"] for j in JOBS}) != len(JOBS):
        problems.append("Job ids are not unique")
    for career in CAREER_PROFILES:
        if len(QUESTIONS.get(career, [])) < 5:
            problems.append(f"{career} has fewer than 5 interview questions")
        if len(CERTS.get(career, [])) < 3:
            problems.append(f"{career} has fewer than 3 certifications")
        for cert in CERTS.get(career, []):
            for sk in cert[3]:
                if sk not in SKILLS:
                    problems.append(f"Certification '{cert[0]}' uses unknown skill '{sk}'")
    return problems


if __name__ == "__main__":
    found = run_checks()
    for p in found:
        print("PROBLEM:", p)
    print("Data check PASSED" if not found else f"Data check FAILED ({len(found)} problems)")
    sys.exit(1 if found else 0)
