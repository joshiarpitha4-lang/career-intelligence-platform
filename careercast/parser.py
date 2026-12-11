"""Resume parser: spaCy EntityRuler (works offline with blank model) + regex durations."""
import re
import spacy
from .taxonomy import SKILLS, ROLES, EDUCATION

_DURATION = re.compile(
    r"(\d+(?:\.\d+)?)\s*\+?\s*(years?|yrs?|months?)|((?:19|20)\d{2})\s*[-–to]+\s*((?:19|20)\d{2}|present)",
    re.I,
)


def _build_nlp():
    try:  # optional: gives ORG entities for institutions
        nlp = spacy.load("en_core_web_sm", disable=["lemmatizer"])
    except OSError:
        nlp = spacy.blank("en")
    ruler = nlp.add_pipe("entity_ruler", config={"overwrite_ents": True}, first=True)
    patterns = []
    for label, table in (("SKILL", SKILLS), ("ROLE", ROLES), ("EDU", EDUCATION)):
        for canon, syns in table.items():
            for s in syns:
                patterns.append({"label": label, "pattern": [{"LOWER": t} for t in s.split()], "id": canon})
    ruler.add_patterns(patterns)
    return nlp


_NLP = None


def _nlp():
    global _NLP
    if _NLP is None:
        _NLP = _build_nlp()
    return _NLP


def parse_resume(text: str) -> dict:
    """Return canonical skills, roles, education, institutions, durations."""
    doc = _nlp()(text)
    out = {"skills": set(), "roles": set(), "education": set(), "institutions": set()}
    for ent in doc.ents:
        canon = ent.ent_id_ or ent.text
        if ent.label_ == "SKILL":
            out["skills"].add(canon)
        elif ent.label_ == "ROLE":
            out["roles"].add(canon)
        elif ent.label_ == "EDU":
            out["education"].add(canon)
        elif ent.label_ == "ORG" and re.search(r"universit|institute|college", ent.text, re.I):
            out["institutions"].add(ent.text)
    # fallback for institutions when no statistical NER available
    for m in re.finditer(r"(?:University|Institute|College) of [A-Z][\w ]+|[A-Z][\w]+ (?:University|Institute|College)", text):
        out["institutions"].add(m.group(0).strip())
    out["durations"] = [m.group(0) for m in _DURATION.finditer(text)]
    out["years_experience"] = _years(text)
    return {k: (sorted(v) if isinstance(v, set) else v) for k, v in out.items()}


def _years(text: str) -> float:
    vals = [float(m.group(1)) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*\+?\s*years?", text, re.I)]
    return max(vals) if vals else 0.0
