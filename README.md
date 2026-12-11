# CareerCast

AI career path prediction: read a resume or a profile, predict the best careers, show skill gaps.

## Install
```
python -m pip install -e .            # library + CLI
python -m pip install -e ".[ui,ml,dev]"   # plus web app, XGBoost/MLflow, tests
python -m spacy download en_core_web_sm
python -m pip install pypdf python-docx   # to read PDF and Word resumes
```

## What is inside
- Resume parser (.txt, .pdf, .docx), profile form with checks, baseline and tuned models, Top-5 recommendations
- **My Profile**: save your skills once (SQLite file `careercast.db`), see saved careers, history and export your roadmap
- Skill gap report, career comparison, cohort analytics with CSV/PDF export
- REST API, command line, MLflow registry, CI accuracy gate, data quality check, pre-commit config

## New in this version
- **Learning Path**: step-by-step skills for a target career, with saved progress and notes
- **Job Recommendations**: sample (made-up) jobs matched to your skills, plus an application tracker
- **Interview Preparation**: sample role, skill-based and behavioral questions, with a practice mode
- **Certifications**: popular certifications for each career (check the provider's site for current details)
- **Settings**: change password, download or delete your data, delete your account
- **Help & Support**: FAQ and a request form (requests stay on your computer)

- **Learning links**: every skill has clickable learning links in Learning Path, Skill Gap Report and My Profile

## Train the models
```
python -m careercast.train_baseline
python -m careercast.tune_models
```

## Use it
- Command line: see `docs/CLI.md` (`python -m careercast --help`)
- REST API: `python -m uvicorn careercast.api:app`, see `docs/API.md`
- Web app: `python -m streamlit run app.py`
- Tests: `python -m pytest -q`
- Data quality check: `python -m careercast.data_check`
- Pre-commit (needs Git): `python -m pip install pre-commit` then `pre-commit install`
- Accuracy gate used in CI: `python -m careercast.ci_gate`

## Documents
- `docs/MODEL_CARD.md`, `docs/DATASET_CARD.md`, `docs/API.md`, `docs/CLI.md`

Data is synthetic. See the model card for limits.
