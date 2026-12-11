"""Calls the running API and prints the answers. Start the API first (see README)."""
import json
import urllib.request

BASE = "http://127.0.0.1:8000"
profile = {"name": "Riya", "skills": ["python", "sql", "machine learning", "pandas"],
           "education_level": "Master's", "years_experience": 3}


def post(path, body):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


print("/predict ->", json.dumps(post("/predict", profile), indent=2))
print("/recommend ->", json.dumps(post("/recommend", profile)["recommendations"][:2], indent=2))
print("/gap-report ->", json.dumps(post("/gap-report", {**profile, "target_career": "ML Engineer"}), indent=2))
