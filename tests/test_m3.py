import pytest

from careercast.gap import gap_report
from careercast.recommend import predict, recommend

DS = ["Python", "SQL", "Machine Learning", "Statistics", "Pandas"]


def test_gap_report_basic():
    g = gap_report(["Python", "SQL"], "Data Scientist")
    assert g["skill_alignment"] == round(2 / 7 * 100)
    assert "Statistics" in g["missing"]
    assert "Statistics" in g["suggestions"]


def test_gap_unknown_career():
    with pytest.raises(ValueError):
        gap_report(["Python"], "Astronaut")


def test_recommend_is_sorted_top5():
    recs = recommend(DS, k=5)
    conf = [r["confidence"] for r in recs]
    assert len(recs) == 5 and conf == sorted(conf, reverse=True)


def test_predict_probabilities():
    r = predict(DS)
    assert abs(sum(r["probabilities"].values()) - 1) < 0.02
    assert "Data Scientist" in list(r["probabilities"])[:2]


def test_accuracy_gate():
    from careercast.ci_gate import THRESHOLD, evaluate
    assert evaluate() >= THRESHOLD


def test_api_endpoints():
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient
    from careercast.api import app
    c = TestClient(app)
    body = {"skills": ["python", "sql"], "education_level": "Bachelor's", "years_experience": 2}
    assert c.get("/health").json() == {"status": "ok"}
    assert "prediction" in c.post("/predict", json=body).json()
    assert len(c.post("/recommend", json=body).json()["recommendations"]) == 5
    assert c.post("/gap-report", json={**body, "target_career": "Data Scientist"}).status_code == 200
    assert c.post("/gap-report", json={**body, "target_career": "Astronaut"}).status_code == 404
    assert c.post("/predict", json={**body, "skills": ["cooking"]}).status_code == 422
