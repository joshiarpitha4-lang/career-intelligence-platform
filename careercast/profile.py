"""Structured profile ingestion with validation."""
from typing import List
from pydantic import BaseModel, Field, field_validator
from .taxonomy import SKILLS, EDUCATION


class UserProfile(BaseModel):
    name: str = Field(default="anonymous", min_length=1)
    skills: List[str] = Field(min_length=1)
    education_level: str
    years_experience: float = Field(ge=0, le=60)
    certifications: List[str] = []

    @field_validator("skills")
    @classmethod
    def canonicalize_skills(cls, v):
        lookup = {s.lower(): c for c, syns in SKILLS.items() for s in syns + [c]}
        out, bad = [], []
        for s in v:
            c = lookup.get(s.strip().lower())
            (out if c else bad).append(c or s)
        if bad:
            raise ValueError(f"Unknown skills: {bad}")
        return sorted(set(out))

    @field_validator("education_level")
    @classmethod
    def valid_edu(cls, v):
        if v not in EDUCATION:
            raise ValueError(f"education_level must be one of {list(EDUCATION)}")
        return v
