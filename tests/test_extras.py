import json

import pytest

from careercast import auth, storage
from careercast.certs import CERTS
from careercast.interview import GENERAL, QUESTIONS, skill_question
from careercast.jobs import JOBS, STATUSES, match_jobs
from careercast.taxonomy import CAREER_PROFILES, SKILLS


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setenv("CAREERCAST_DB", str(tmp_path / "test.db"))


def test_learning_progress_roundtrip():
    storage.set_progress("a", "Data Scientist", "Statistics", True, "my notes")
    storage.set_progress("a", "Data Scientist", "Pandas", False)
    prog = storage.get_progress("a", "Data Scientist")
    assert prog["Statistics"] == {"done": True, "proof": "my notes"}
    assert prog["Pandas"]["done"] is False
    assert storage.get_progress("b", "Data Scientist") == {}


def test_applications_status_and_notes():
    storage.set_application("a", "J001", "Saved")
    storage.set_application("a", "J001", "Applied", "sent on Monday")
    storage.set_application("a", "J001", "Interview")  # keeps old notes
    apps = storage.list_applications("a")
    assert len(apps) == 1 and apps[0]["status"] == "Interview" and apps[0]["notes"] == "sent on Monday"
    storage.remove_application("a", "J001")
    assert storage.list_applications("a") == []


def test_support_requests():
    storage.add_support_request("a", "Jobs", "Not working")
    assert storage.list_support_requests("a")[0]["topic"] == "Jobs"
    assert storage.list_support_requests("b") == []


def test_export_and_delete_user_data():
    storage.save_profile("a", "A", ["Python"], "Master's", 2, [])
    storage.save_career("a", "Data Scientist", 0.8, 0.4)
    storage.set_progress("a", "Data Scientist", "SQL", True)
    storage.set_application("a", "J002", "Saved")
    storage.add_support_request("a", "Other", "hi")
    data = storage.export_user_data("a")
    json.dumps(data, default=str)
    assert data["profile"]["name"] == "A" and len(data["saved_careers"]) == 1
    assert len(data["learning_progress"]) == 1 and len(data["applications"]) == 1
    storage.delete_user_data("a")
    again = storage.export_user_data("a")
    assert again["profile"] is None and again["applications"] == [] and again["learning_progress"] == []


def test_change_password_and_delete_user(tmp_path, monkeypatch):
    monkeypatch.setattr(auth, "USERS_FILE", tmp_path / "users.json")
    assert auth.register("riya", "secret1")[0]
    assert auth.change_password("riya", "wrong", "newpass1")[0] is False
    assert auth.change_password("riya", "secret1", "abc")[0] is False
    assert auth.change_password("riya", "secret1", "newpass1")[0] is True
    assert auth.login("riya", "newpass1") and not auth.login("riya", "secret1")
    auth.delete_user("riya")
    assert not auth.login("riya", "newpass1")


def test_jobs_data_is_valid():
    assert len(JOBS) >= 30 and len({j["id"] for j in JOBS}) == len(JOBS)
    for j in JOBS:
        assert j["career"] in CAREER_PROFILES and set(j["skills"]) <= set(SKILLS)
    assert "Applied" in STATUSES


def test_match_jobs_sorted_and_limited():
    res = match_jobs(["Python", "SQL", "Machine Learning", "Statistics", "Pandas"], "Master's", 3, top=5)
    scores = [r["score"] for r in res]
    assert len(res) == 5 and scores == sorted(scores, reverse=True)
    assert all(0 <= r["score"] <= 1 for r in res)
    remote = match_jobs(["Python"], "Bachelor's", 1, top=50, location="Remote")
    assert all(r["location"] == "Remote" for r in remote)


def test_interview_and_certification_content():
    for career in CAREER_PROFILES:
        assert len(QUESTIONS[career]) >= 5 and len(CERTS[career]) >= 3
        for q, hint in QUESTIONS[career]:
            assert q.endswith(("?", ".")) and hint
        for name, provider, level, skills in CERTS[career]:
            assert set(skills) <= set(SKILLS)
    assert len(GENERAL) >= 5
    assert "Docker" in skill_question("Docker")[0]
