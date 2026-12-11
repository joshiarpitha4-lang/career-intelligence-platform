"""Saves profiles, analysis history and saved careers in a small SQLite file.
Set the environment variable CAREERCAST_DB to use another file."""
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime

_SCHEMA = """
CREATE TABLE IF NOT EXISTS profiles (
    username TEXT PRIMARY KEY, name TEXT, education TEXT, years_experience REAL,
    skills TEXT, certifications TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, source TEXT, top_career TEXT,
    confidence REAL, n_skills INTEGER, created_at TEXT);
CREATE TABLE IF NOT EXISTS saved_careers (
    username TEXT, career TEXT, confidence REAL, skill_alignment REAL, saved_at TEXT,
    PRIMARY KEY (username, career));
CREATE TABLE IF NOT EXISTS learning_progress (
    username TEXT, career TEXT, skill TEXT, done INTEGER, proof TEXT, updated_at TEXT,
    PRIMARY KEY (username, career, skill));
CREATE TABLE IF NOT EXISTS applications (
    username TEXT, job_id TEXT, status TEXT, notes TEXT, updated_at TEXT,
    PRIMARY KEY (username, job_id));
CREATE TABLE IF NOT EXISTS support_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, topic TEXT, message TEXT, created_at TEXT);
"""


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _connect():
    con = sqlite3.connect(os.environ.get("CAREERCAST_DB", "careercast.db"))
    con.row_factory = sqlite3.Row
    con.executescript(_SCHEMA)
    return con


def _run(sql, params=(), fetch=False):
    with closing(_connect()) as con:
        with con:
            cur = con.execute(sql, params)
            return [dict(r) for r in cur.fetchall()] if fetch else None


def save_profile(username, name, skills, education, years, certifications=None):
    _run("INSERT OR REPLACE INTO profiles VALUES (?,?,?,?,?,?,?)",
         (username, name, education, float(years), json.dumps(list(skills)),
          json.dumps(list(certifications or [])), _now()))


def get_profile(username):
    rows = _run("SELECT * FROM profiles WHERE username=?", (username,), fetch=True)
    if not rows:
        return None
    p = rows[0]
    p["skills"] = json.loads(p["skills"])
    p["certifications"] = json.loads(p["certifications"])
    return p


def log_prediction(username, source, top_career, confidence, n_skills):
    _run("INSERT INTO predictions (username, source, top_career, confidence, n_skills, created_at) "
         "VALUES (?,?,?,?,?,?)", (username, source, top_career, float(confidence), int(n_skills), _now()))


def list_predictions(username, limit=20):
    return _run("SELECT created_at, source, top_career, confidence, n_skills FROM predictions "
                "WHERE username=? ORDER BY id DESC LIMIT ?", (username, limit), fetch=True)


def count_predictions(username):
    return _run("SELECT COUNT(*) AS n FROM predictions WHERE username=?", (username,), fetch=True)[0]["n"]


def save_career(username, career, confidence=None, skill_alignment=None):
    _run("INSERT OR REPLACE INTO saved_careers VALUES (?,?,?,?,?)",
         (username, career, confidence, skill_alignment, _now()))


def list_saved(username):
    return _run("SELECT career, confidence, skill_alignment, saved_at FROM saved_careers "
                "WHERE username=? ORDER BY saved_at DESC", (username,), fetch=True)


def remove_saved(username, career):
    _run("DELETE FROM saved_careers WHERE username=? AND career=?", (username, career))


# ---------- learning path ----------
def set_progress(username, career, skill, done, proof=""):
    _run("INSERT OR REPLACE INTO learning_progress VALUES (?,?,?,?,?,?)",
         (username, career, skill, int(bool(done)), proof or "", _now()))


def get_progress(username, career):
    rows = _run("SELECT skill, done, proof FROM learning_progress WHERE username=? AND career=?",
                (username, career), fetch=True)
    return {r["skill"]: {"done": bool(r["done"]), "proof": r["proof"]} for r in rows}


# ---------- job applications ----------
def set_application(username, job_id, status, notes=None):
    old = _run("SELECT notes FROM applications WHERE username=? AND job_id=?", (username, job_id), fetch=True)
    if notes is None:
        notes = old[0]["notes"] if old else ""
    _run("INSERT OR REPLACE INTO applications VALUES (?,?,?,?,?)", (username, job_id, status, notes, _now()))


def list_applications(username):
    return _run("SELECT job_id, status, notes, updated_at FROM applications WHERE username=? "
                "ORDER BY updated_at DESC", (username,), fetch=True)


def remove_application(username, job_id):
    _run("DELETE FROM applications WHERE username=? AND job_id=?", (username, job_id))


# ---------- help and support ----------
def add_support_request(username, topic, message):
    _run("INSERT INTO support_requests (username, topic, message, created_at) VALUES (?,?,?,?)",
         (username, topic, message, _now()))


def list_support_requests(username, limit=5):
    return _run("SELECT topic, message, created_at FROM support_requests WHERE username=? "
                "ORDER BY id DESC LIMIT ?", (username, limit), fetch=True)


# ---------- settings: download or delete my data ----------
def export_user_data(username):
    def rows(sql):
        return _run(sql, (username,), fetch=True)
    return {
        "profile": get_profile(username),
        "history": list_predictions(username, 100000),
        "saved_careers": list_saved(username),
        "learning_progress": rows("SELECT career, skill, done, proof, updated_at FROM learning_progress WHERE username=?"),
        "applications": list_applications(username),
        "support_requests": rows("SELECT topic, message, created_at FROM support_requests WHERE username=?"),
    }


def delete_user_data(username):
    for table in ("profiles", "predictions", "saved_careers", "learning_progress", "applications", "support_requests"):
        _run(f"DELETE FROM {table} WHERE username=?", (username,))
