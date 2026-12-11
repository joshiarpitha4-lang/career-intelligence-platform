"""FastAPI service: /predict, /recommend, /gap-report."""
from fastapi import FastAPI, HTTPException

from .gap import gap_report
from .profile import UserProfile
from .recommend import predict, recommend
from .taxonomy import CAREER_PROFILES

app = FastAPI(title="CareerCast API", version="0.3.0")


class GapRequest(UserProfile):
    target_career: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/careers")
def careers():
    return {"careers": list(CAREER_PROFILES)}


@app.post("/predict")
def predict_endpoint(p: UserProfile):
    return predict(p.skills, p.education_level, p.years_experience)


@app.post("/recommend")
def recommend_endpoint(p: UserProfile, k: int = 5):
    return {"recommendations": recommend(p.skills, p.education_level, p.years_experience, k)}


@app.post("/gap-report")
def gap_endpoint(req: GapRequest):
    try:
        return gap_report(req.skills, req.target_career)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
