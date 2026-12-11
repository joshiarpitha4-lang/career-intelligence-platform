import io

import pytest

from careercast import storage
from careercast.resume_io import read_resume


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setenv("CAREERCAST_DB", str(tmp_path / "test.db"))


def test_profile_roundtrip_and_update():
    storage.save_profile("sam", "Sam", ["Python", "SQL"], "Master's", 3, ["AWS CP"])
    p = storage.get_profile("sam")
    assert p["skills"] == ["Python", "SQL"] and p["education"] == "Master's" and p["certifications"] == ["AWS CP"]
    storage.save_profile("sam", "Sam S", ["Python"], "PhD", 4)
    assert storage.get_profile("sam")["name"] == "Sam S"
    assert storage.get_profile("nobody") is None


def test_history_newest_first_and_per_user():
    storage.log_prediction("a", "resume", "Data Scientist", 0.8, 5)
    storage.log_prediction("a", "form", "ML Engineer", 0.6, 4)
    storage.log_prediction("b", "form", "Product Manager", 0.7, 3)
    hist = storage.list_predictions("a")
    assert [h["top_career"] for h in hist] == ["ML Engineer", "Data Scientist"]
    assert storage.count_predictions("a") == 2 and storage.count_predictions("b") == 1


def test_saved_careers_no_duplicates_and_remove():
    storage.save_career("a", "Data Scientist", 0.8, 0.5)
    storage.save_career("a", "Data Scientist", 0.9, 0.6)
    assert len(storage.list_saved("a")) == 1
    storage.remove_saved("a", "Data Scientist")
    assert storage.list_saved("a") == []


def test_read_txt_and_unsupported():
    assert "Python" in read_resume("cv.txt", b"Skills: Python")
    with pytest.raises(ValueError):
        read_resume("cv.png", b"x")


def test_read_pdf():
    pytest.importorskip("pypdf")
    canvas = pytest.importorskip("reportlab.pdfgen.canvas")
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(72, 700, "Skills: Python, SQL")
    c.save()
    assert "Python" in read_resume("cv.pdf", buf.getvalue())


def test_read_docx():
    docx = pytest.importorskip("docx")
    d = docx.Document()
    d.add_paragraph("Skills: Python, SQL")
    buf = io.BytesIO()
    d.save(buf)
    assert "Python" in read_resume("cv.docx", buf.getvalue())


def test_data_check_passes():
    from careercast.data_check import run_checks
    assert run_checks() == []
