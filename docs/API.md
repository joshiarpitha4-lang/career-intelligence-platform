# CareerCast REST API

Start it: `python -m uvicorn careercast.api:app`. Interactive docs: http://127.0.0.1:8000/docs

## Profile body (used by most endpoints)
```json
{"name": "Sam", "skills": ["python", "sql"], "education_level": "Master's", "years_experience": 3}
```
`skills` accepts synonyms (for example "py" becomes "Python"). `education_level` is one of `Bachelor's`, `Master's`, `PhD`. `years_experience` is 0 to 60.

| Method and path | Body | Returns |
|---|---|---|
| `GET /health` | none | `{"status": "ok"}` |
| `GET /careers` | none | list of known careers |
| `POST /predict` | profile | `prediction`, `probability`, `probabilities`, `top_skills` |
| `POST /recommend?k=5` | profile | `recommendations`: career, confidence, skill_alignment, missing_skills |
| `POST /gap-report` | profile + `target_career` | skill_alignment (%), have, missing, suggestions |

## Errors
- `422`: the input is not valid (for example an unknown skill).
- `404`: `/gap-report` was asked about a career that does not exist.
