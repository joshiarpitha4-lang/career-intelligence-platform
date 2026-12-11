from pathlib import Path

import pytest

from careercast.batch import benchmark, clean_skills, predict_cohort
from careercast.data import make_dataset
from careercast.recommend import predict, recommend

ROOT = Path(__file__).resolve().parent.parent
DS_RESUME = ("Data Scientist with 3 years of experience.\n"
             "Skills: Python, SQL, Machine Learning, Pandas, Statistics.\n"
             "Education: Master of Science, Stanford University, 2016-2018.")


def test_clean_skills_maps_synonyms_and_drops_unknown():
    assert clean_skills("py; K8s, cooking") == ["Kubernetes", "Python"]


def test_batch_of_1000_profiles_is_fast():
    assert benchmark(1000) < 240  # goal from the project plan: under 4 minutes


def test_cohort_output_columns_and_ranges():
    res = predict_cohort(make_dataset(n=50, seed=3))
    assert {"top_career", "confidence", "skill_alignment", "missing_skills"} <= set(res.columns)
    assert res["confidence"].between(0, 1).all()


def test_regression_known_profile_stays_data_scientist():
    r = predict(["Python", "SQL", "Machine Learning", "Statistics", "Pandas"])
    assert r["prediction"] == "Data Scientist"
    recs = recommend(["Python", "SQL", "Machine Learning", "Statistics", "Pandas"], k=5)
    assert recs[0]["career"] == "Data Scientist" and len(recs) == 5


def test_docs_exist():
    for name in ("README.md", "docs/MODEL_CARD.md", "docs/DATASET_CARD.md", "docs/API.md", "docs/CLI.md"):
        assert (ROOT / name).exists(), name


def test_parse_profile_predict_pipeline():
    pytest.importorskip("spacy")
    pytest.importorskip("pydantic")
    from careercast.parser import parse_resume
    from careercast.profile import UserProfile
    parsed = parse_resume(DS_RESUME)
    assert set(parsed["skills"]) == {"Python", "SQL", "Machine Learning", "Pandas", "Statistics"}
    assert "Data Scientist" in parsed["roles"] and parsed["years_experience"] == 3
    prof = UserProfile(name="T", skills=parsed["skills"], education_level=parsed["education"][0],
                       years_experience=parsed["years_experience"])
    assert recommend(prof.skills, prof.education_level, prof.years_experience)[0]["career"] == "Data Scientist"


def test_cli_end_to_end(tmp_path):
    pytest.importorskip("pydantic")
    from careercast.cli import main
    user = str(tmp_path / "u.json")
    assert main(["profile", "--name", "Sam", "--skills", "python,sql,machine learning",
                 "--education", "Master's", "--years", "3", "--out", user]) == 0
    assert main(["predict", "--profile", user]) == 0
    assert main(["recommend", "--profile", user, "--k", "3"]) == 0
    assert main(["gap-report", "--profile", user, "--career", "Data Scientist"]) == 0
    out = tmp_path / "roadmap.csv"
    assert main(["export", "--profile", user, "--format", "csv", "--out", str(out)]) == 0
    assert out.exists() and out.stat().st_size > 0
    assert main(["profile", "--skills", "cooking", "--out", str(tmp_path / "bad.json")]) == 1
    assert main(["gap-report", "--profile", user, "--career", "Astronaut"]) == 1
