import re
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
from pydantic import ValidationError

from careercast import auth, extra_pages as extra, storage
from careercast.resume_io import read_resume
from careercast.resources import links_markdown
from careercast.data import featurize, make_dataset
from careercast.parser import parse_resume
from careercast.profile import UserProfile
from careercast.gap import gap_report
from careercast.recommend import recommend
from careercast.report import build_rows, to_cohort_pdf_bytes, to_csv_bytes, to_pdf_bytes
from careercast.taxonomy import CAREER_PROFILES, EDUCATION, SKILL_LIST
from careercast.batch import cohort_from_csv, predict_cohort
from careercast.data import make_dataset as make_cohort_data

st.set_page_config(page_title="CareerCast", page_icon="🧭", layout="wide")
REPORT = Path("reports/baseline_report.md")
MODEL = Path("reports/baseline_lr.joblib")
BEST = Path("reports/best_model.joblib")
COMPARE = Path("reports/model_comparison.md")

@st.cache_resource(show_spinner="Setting up the models (first start only, about 1 to 2 minutes)...")
def ensure_models():
    if BEST.exists() and MODEL.exists() and REPORT.exists() and COMPARE.exists():
        return True
    Path("reports").mkdir(exist_ok=True)
    from careercast import train_baseline, tune_models
    train_baseline.main()
    tune_models.main()
    return True


ensure_models()


st.session_state.setdefault("user", None)
st.session_state.setdefault("history", [])


def predict(skills, edu, years):
    if not MODEL.exists():
        return None
    clf = joblib.load(MODEL)
    df = pd.DataFrame([{"skills": skills, "education": edu, "years_experience": years}])
    probs = clf.predict_proba(featurize(df))[0]
    return pd.Series(probs, index=clf.classes_).sort_values(ascending=False)


def show_prediction(probs):
    if probs is None:
        st.warning("Model not found. Run: python -m careercast.train_baseline")
        return
    st.subheader("Baseline prediction")
    st.success(f"Top career: {probs.index[0]} ({probs.iloc[0]:.0%})")
    st.bar_chart(probs)


# ---------------- Login page ----------------
def login_page():
    st.title("🧭 CareerCast")
    st.caption("Predicting career paths with AI-powered skill intelligence")
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        tab1, tab2 = st.tabs(["Login", "Sign up"])
        with tab1:
            with st.form("login_form"):
                u = st.text_input("Username")
                p = st.text_input("Password", type="password")
                if st.form_submit_button("Login"):
                    if auth.login(u, p):
                        st.session_state.user = u.strip().lower()
                        st.rerun()
                    else:
                        st.error("Wrong username or password.")
        with tab2:
            st.info("First time? Create an account here, then log in.")
            with st.form("signup_form"):
                u = st.text_input("Choose username")
                p = st.text_input("Choose password", type="password")
                if st.form_submit_button("Create account"):
                    ok, msg = auth.register(u, p)
                    (st.success if ok else st.error)(msg)


# ---------------- helpers: saved profile ----------------
def my_defaults():
    """Skills, education, years and profile of the logged-in user (or simple defaults)."""
    prof = storage.get_profile(st.session_state.user)
    if prof:
        skills = [x for x in prof["skills"] if x in SKILL_LIST]
        return skills, prof["education"], float(prof["years_experience"]), prof
    return ["Python", "SQL"], "Bachelor's", 1.0, None


def edu_index(edu):
    options = list(EDUCATION)
    return options.index(edu) if edu in options else 0


def profile_version(prof):
    return prof["updated_at"] if prof else "none"


# ---------------- Dashboard ----------------
def dashboard():
    user = st.session_state.user
    st.title(f"Welcome, {user.title()} 👋")
    st.caption("Milestone 1: Parsing & Baseline | Milestone 2: Advanced ML & Recommendations | Milestone 3: Skill Gap & API | Milestone 4: Cohorts & Comparison")
    text = REPORT.read_text() if REPORT.exists() else ""
    c1, c2, c3, c4 = st.columns(4)

    def grab(label):
        m = re.search(label + r": ([\d.]+%)", text)
        return m.group(1) if m else "n/a"

    c1.metric("Top-1 accuracy", grab("Top-1 accuracy"), help="Target: 65% or more")
    c2.metric("Top-3 accuracy", grab("Top-3 accuracy"))
    c3.metric("Coverage", grab("Coverage \\(confidence >= 0.4\\)"))
    c4.metric("Your saved analyses", storage.count_predictions(user))
    if not text:
        st.warning("No report yet. Run: python -m careercast.train_baseline")
    if storage.get_profile(user) is None:
        st.info("You have not saved a profile yet. Open 'My Profile' to add your skills once, and every page will use them.")

    left, right = st.columns(2)
    with left:
        st.subheader("Careers in training data")
        st.bar_chart(make_dataset()["career"].value_counts())
    with right:
        st.subheader("Your recent analyses")
        hist = storage.list_predictions(user, 10)
        if hist:
            st.dataframe(pd.DataFrame(hist).rename(columns={
                "created_at": "When", "source": "From", "top_career": "Top career",
                "confidence": "Confidence", "n_skills": "Skills"}), use_container_width=True, hide_index=True)
        else:
            st.info("Nothing yet. Open 'Resume Parsing', 'Profile Form' or 'Career Recommendations'.")


# ---------------- My Profile ----------------
def my_profile_page():
    user = st.session_state.user
    st.header("My Profile")
    skills0, edu0, years0, prof = my_defaults()
    with st.form("my_profile_form"):
        name = st.text_input("Name", value=prof["name"] if prof else user.title())
        skills = st.multiselect("Skills", SKILL_LIST, default=skills0 if prof else [])
        edu = st.selectbox("Education level", list(EDUCATION), index=edu_index(edu0))
        years = st.number_input("Years of experience", 0.0, 60.0, years0, 0.5)
        certs = st.text_input("Certifications (comma separated, optional)",
                              value=", ".join(prof["certifications"]) if prof else "")
        saved = st.form_submit_button("Save profile")
    if saved:
        try:
            p = UserProfile(name=name, skills=skills, education_level=edu, years_experience=years,
                            certifications=[c.strip() for c in certs.split(",") if c.strip()])
        except ValidationError as e:
            st.error("Please fix the form: " + "; ".join(err["msg"] for err in e.errors()))
            return
        storage.save_profile(user, p.name, p.skills, p.education_level, p.years_experience, p.certifications)
        st.success("Profile saved. Other pages will use it automatically.")
        prof = storage.get_profile(user)
    if not prof:
        st.info("Save your profile once. The Recommendations, Skill Gap and Comparison pages will fill in your skills for you.")
        return

    c1, c2, c3 = st.columns(3)
    c1.metric("Skills", len(prof["skills"]))
    c2.metric("Years of experience", prof["years_experience"])
    c3.metric("Education", prof["education"])
    st.write("**Skills:** " + ", ".join(prof["skills"]))
    if prof["certifications"]:
        st.write("**Certifications:** " + ", ".join(prof["certifications"]))

    if BEST.exists():
        st.subheader("Your best matches right now")
        recs = recommend(prof["skills"], prof["education"], prof["years_experience"], k=3)
        st.dataframe(pd.DataFrame([{
            "Career": r["career"], "Confidence": f"{r['confidence']:.0%}",
            "Skill alignment": f"{r['skill_alignment']:.0%}",
            "Missing skills": ", ".join(r["missing_skills"]) or "none"} for r in recs]),
            use_container_width=True, hide_index=True)

    st.subheader("Saved careers")
    saved_list = storage.list_saved(user)
    if not saved_list:
        st.info("Nothing saved yet. Open 'Career Recommendations' and save the careers you like.")
    for item in saved_list:
        gap = gap_report(prof["skills"], item["career"])
        c1, c2, c3 = st.columns([3, 2, 1])
        c1.write(f"**{item['career']}**")
        c2.write(f"Skill match now: {gap['skill_alignment']}%")
        if c3.button("Remove", key=f"rm_{item['career']}"):
            storage.remove_saved(user, item["career"])
            st.rerun()
        with st.expander(f"Skill gap for {item['career']}"):
            st.write("Missing: " + (", ".join(gap["missing"]) or "nothing, you have all core skills"))
            for skill, tip in gap["suggestions"].items():
                st.write(f"**{skill}:** {tip}")
                st.markdown(links_markdown(skill))

    st.subheader("History")
    hist = storage.list_predictions(user, 20)
    if hist:
        st.dataframe(pd.DataFrame(hist).rename(columns={
            "created_at": "When", "source": "From", "top_career": "Top career",
            "confidence": "Confidence", "n_skills": "Skills"}), use_container_width=True, hide_index=True)
    else:
        st.info("No analyses yet.")

    st.subheader("Export your roadmap")
    rows = build_rows(prof["skills"], prof["education"], prof["years_experience"])
    d1, d2 = st.columns(2)
    d1.download_button("Export to CSV", to_csv_bytes(rows), "my_roadmap.csv", "text/csv")
    try:
        d2.download_button("Export to PDF", to_pdf_bytes(prof["name"], rows), "my_roadmap.pdf", "application/pdf")
    except ImportError:
        d2.info("For PDF export run: pip install reportlab")


# ---------------- Resume parsing ----------------
def resume_page():
    user = st.session_state.user
    st.header("Resume Parsing (spaCy NER)")
    up = st.file_uploader("Upload a resume (.txt, .pdf or .docx) or paste the text below",
                          type=["txt", "pdf", "docx"])
    default = ""
    if up is not None:
        try:
            default = read_resume(up.name, up.getvalue())
            if not default.strip():
                st.warning("No text found in this file. Scanned (image) PDFs are not supported.")
        except ImportError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"Could not read the file: {e}")
    text = st.text_area("Resume text", value=default, height=250)
    if st.button("Analyze") and text.strip():
        st.session_state.parsed = parse_resume(text)
        p = st.session_state.parsed
        if p["skills"]:
            edu = (p["education"] or ["Bachelor's"])[0]
            probs = predict(p["skills"], edu, p["years_experience"])
            if probs is not None:
                storage.log_prediction(user, "resume", probs.index[0], probs.iloc[0], len(p["skills"]))
    p = st.session_state.get("parsed")
    if not p:
        return
    c1, c2 = st.columns(2)
    c1.subheader("Parsed entities")
    c1.json(p)
    if not p["skills"]:
        st.warning("No skills found. Add a skills section.")
        return
    edu = (p["education"] or ["Bachelor's"])[0]
    with c2:
        show_prediction(predict(p["skills"], edu, p["years_experience"]))
    if st.button("Save these skills to My Profile"):
        prev = storage.get_profile(user)
        storage.save_profile(user, prev["name"] if prev else user.title(), p["skills"], edu,
                             p["years_experience"], prev["certifications"] if prev else [])
        st.success("Saved. Other pages will use these skills now.")


# ---------------- Profile form ----------------
def form_page():
    user = st.session_state.user
    st.header("Profile Form")
    skills0, edu0, years0, prof = my_defaults()
    with st.form("profile_form"):
        name = st.text_input("Name", value=prof["name"] if prof else "")
        skills = st.multiselect("Skills", SKILL_LIST, default=skills0 if prof else [])
        edu = st.selectbox("Education level", list(EDUCATION), index=edu_index(edu0))
        years = st.number_input("Years of experience", 0.0, 60.0, years0, 0.5)
        certs = st.text_input("Certifications (comma separated, optional)",
                              value=", ".join(prof["certifications"]) if prof else "")
        submitted = st.form_submit_button("Predict my career")
    if submitted:
        try:
            p = UserProfile(name=name, skills=skills, education_level=edu, years_experience=years,
                            certifications=[c.strip() for c in certs.split(",") if c.strip()])
        except ValidationError as e:
            st.error("Please fix the form: " + "; ".join(err["msg"] for err in e.errors()))
            return
        storage.save_profile(user, p.name, p.skills, p.education_level, p.years_experience, p.certifications)
        st.caption("Your profile was saved to 'My Profile'.")
        st.json(p.model_dump())
        probs = predict(p.skills, p.education_level, p.years_experience)
        show_prediction(probs)
        if probs is not None:
            storage.log_prediction(user, "form", probs.index[0], probs.iloc[0], len(p.skills))


# ---------------- Milestone 2: model comparison ----------------
def compare_page():
    st.header("Model Comparison (Milestone 2)")
    if not COMPARE.exists():
        st.warning("No comparison yet. Run: python -m careercast.tune_models")
        return
    text = COMPARE.read_text()
    rows = re.findall(r"\| ([A-Za-z ]+?) \| ([\d.]+) \| ([\d.]+) \|", text)
    if rows:
        df = pd.DataFrame(rows, columns=["Model", "Macro F1", "Top-5 Recall"]).astype(
            {"Macro F1": float, "Top-5 Recall": float})
        best = df.loc[df["Macro F1"].idxmax()]
        st.success(f"Best model: {best['Model']} (macro F1 {best['Macro F1']:.3f}, target >= 0.80)")
        st.bar_chart(df.set_index("Model")["Macro F1"])
        st.dataframe(df, use_container_width=True, hide_index=True)
    st.markdown(text)


# ---------------- Milestone 2: Top-5 recommendations ----------------
def reco_page():
    user = st.session_state.user
    st.header("Career Recommendations (Top-5)")
    if not BEST.exists():
        st.warning("Best model not found. Run: python -m careercast.tune_models")
        return
    skills0, edu0, years0, prof = my_defaults()
    with st.form("reco_form"):
        skills = st.multiselect("Your skills", SKILL_LIST, default=skills0)
        edu = st.selectbox("Education level", list(EDUCATION), index=edu_index(edu0))
        years = st.number_input("Years of experience", 0.0, 60.0, years0, 0.5)
        go = st.form_submit_button("Get recommendations")
    if go:
        if not skills:
            st.error("Pick at least one skill.")
            return
        st.session_state.reco = recommend(skills, edu, years, k=5)
        r0 = st.session_state.reco[0]
        storage.log_prediction(user, "top-5", r0["career"], r0["confidence"], len(skills))
    recs = st.session_state.get("reco")
    if not recs:
        return
    table = pd.DataFrame([{
        "Rank": i + 1, "Career": r["career"],
        "Confidence": f"{r['confidence']:.0%}",
        "Skill alignment": f"{r['skill_alignment']:.0%}",
        "Missing skills": ", ".join(r["missing_skills"]) or "none"} for i, r in enumerate(recs)])
    st.success(f"Top recommendation: {recs[0]['career']} ({recs[0]['confidence']:.0%} confidence)")
    st.dataframe(table, use_container_width=True, hide_index=True)
    st.bar_chart(pd.Series({r["career"]: r["confidence"] for r in recs}))
    st.subheader("Save a career to My Profile")
    already = {x["career"] for x in storage.list_saved(user)}
    for r in recs:
        label = f"Saved: {r['career']}" if r["career"] in already else f"Save {r['career']}"
        if st.button(label, key=f"save_{r['career']}", disabled=r["career"] in already):
            storage.save_career(user, r["career"], r["confidence"], r["skill_alignment"])
            st.rerun()


# ---------------- Milestone 3: skill gap report ----------------
def gap_page():
    st.header("Skill Gap Report")
    if not BEST.exists():
        st.warning("Best model not found. Run: python -m careercast.tune_models")
        return
    skills0, edu0, years0, prof = my_defaults()
    ver = profile_version(prof)
    skills = st.multiselect("Your skills", SKILL_LIST, default=skills0, key=f"gap_skills_{ver}")
    edu = st.selectbox("Education level", list(EDUCATION), index=edu_index(edu0), key=f"gap_edu_{ver}")
    years = st.number_input("Years of experience", 0.0, 60.0, years0, 0.5, key=f"gap_years_{ver}")
    if not skills:
        st.info("Pick at least one skill.")
        return
    recs = recommend(skills, edu, years, k=5)
    target = st.selectbox("Target career", [r["career"] for r in recs])
    g = gap_report(skills, target)
    st.progress(g["skill_alignment"] / 100, text=f"Skill alignment: {g['skill_alignment']}%")
    c1, c2 = st.columns(2)
    c1.subheader("You already have")
    for s in g["have"] or ["Nothing from the core list yet"]:
        c1.write(f"✅ {s}")
    c2.subheader(f"Missing for {target}")
    for s in g["missing"] or ["Nothing, you have all core skills"]:
        c2.write(f"❌ {s}")
    if g["suggestions"]:
        st.subheader("How to improve")
        for s, tip in g["suggestions"].items():
            st.write(f"**{s}:** {tip}")
            st.markdown(links_markdown(s))
    st.subheader("Export your roadmap")
    rows = build_rows(skills, edu, years)
    d1, d2 = st.columns(2)
    d1.download_button("Export to CSV", to_csv_bytes(rows), "careercast_roadmap.csv", "text/csv")
    try:
        d2.download_button("Export to PDF", to_pdf_bytes(st.session_state.user, rows),
                           "careercast_roadmap.pdf", "application/pdf")
    except ImportError:
        d2.info("For PDF export run: pip install reportlab")


# ---------------- Milestone 4: career comparison ----------------
def compare_careers_page():
    st.header("Career Comparison")
    careers = list(CAREER_PROFILES)
    c1, c2 = st.columns(2)
    a = c1.selectbox("Career A", careers, index=0)
    b = c2.selectbox("Career B", careers, index=1)
    skills0, _, _, prof = my_defaults()
    skills = st.multiselect("Your skills (optional)", SKILL_LIST, default=skills0,
                            key=f"cmp_skills_{profile_version(prof)}")
    if a == b:
        st.info("Pick two different careers.")
        return
    sa, sb = CAREER_PROFILES[a], CAREER_PROFILES[b]
    shared = [s for s in sa if s in sb]
    scores = {}
    for col, name, core in ((c1, a, sa), (c2, b, sb)):
        have = [s for s in core if s in skills]
        pct = round(len(have) / len(core) * 100)
        scores[name] = pct
        col.progress(pct / 100, text=f"Your match with {name}: {pct}%")
        col.write("**Core skills**")
        for s in core:
            col.write(("✅ " if s in skills else "▫️ ") + s)
    st.subheader("What they share")
    st.write(", ".join(shared) or "No shared core skills.")
    st.subheader("Only for each career")
    d1, d2 = st.columns(2)
    d1.write(f"**Only {a}:** " + (", ".join(s for s in sa if s not in sb) or "none"))
    d2.write(f"**Only {b}:** " + (", ".join(s for s in sb if s not in sa) or "none"))
    st.bar_chart(pd.Series(scores, name="Your skill match (%)"))


# ---------------- Milestone 4: cohort analytics ----------------
def cohort_page():
    st.header("Cohort Analytics")
    if not BEST.exists():
        st.warning("Best model not found. Run: python -m careercast.tune_models")
        return
    src = st.radio("Cohort data", ["Sample cohort (made-up)", "Upload CSV"], horizontal=True)
    if src.startswith("Sample"):
        n = st.slider("Number of students", 100, 2000, 500, 100)
        df = make_cohort_data(n=n, seed=11)
    else:
        up = st.file_uploader("CSV with columns: skills (separated by ;), education, years_experience", type=["csv"])
        if up is None:
            st.info("Upload a CSV to see the analytics.")
            return
        try:
            df, skipped = cohort_from_csv(up)
        except Exception as e:
            st.error(str(e))
            return
        if skipped:
            st.warning(f"{skipped} rows were skipped (no known skills).")
        if df.empty:
            return
    res = predict_cohort(df)
    c1, c2, c3 = st.columns(3)
    c1.metric("Students", len(res))
    c2.metric("Average confidence", f"{res['confidence'].mean():.0%}")
    c3.metric("Average skill alignment", f"{res['skill_alignment'].mean():.0%}")
    dist = res["top_career"].value_counts()
    missing = pd.Series([s for m in res["missing_skills"] for s in m]).value_counts().head(10)
    st.subheader("Predicted careers")
    st.bar_chart(dist)
    st.subheader("Most common missing skills")
    st.bar_chart(missing)
    show = res.copy()
    show["skills"] = show["skills"].apply("; ".join)
    show["missing_skills"] = show["missing_skills"].apply("; ".join)
    d1, d2 = st.columns(2)
    d1.download_button("Export results to CSV", show.to_csv(index=False).encode("utf-8"),
                       "careercast_cohort.csv", "text/csv")
    try:
        d2.download_button("Export summary to PDF",
                           to_cohort_pdf_bytes(len(res), res["confidence"].mean(), res["skill_alignment"].mean(),
                                               dist.to_dict(), missing.to_dict()),
                           "careercast_cohort.pdf", "application/pdf")
    except ImportError:
        d2.info("For PDF export run: pip install reportlab")


# ---------------- Report ----------------
def report_page():
    st.header("Prediction Report")
    if REPORT.exists():
        text = REPORT.read_text()
        st.markdown(text)
        st.download_button("Download report", text, "baseline_report.md")
    else:
        st.warning("No report yet. Run: python -m careercast.train_baseline")


# ---------------- Main ----------------
if not st.session_state.user:
    login_page()
    st.stop()

PAGES = {
    "Dashboard": dashboard, "My Profile": my_profile_page, "Resume Parsing": resume_page,
    "Profile Form": form_page, "Model Comparison": compare_page,
    "Career Recommendations": reco_page, "Skill Gap Report": gap_page,
    "Career Comparison": compare_careers_page, "Cohort Analytics": cohort_page,
    "Learning Path": extra.learning_path_page, "Job Recommendations": extra.jobs_page,
    "Interview Preparation": extra.interview_page, "Certifications": extra.certs_page,
    "Prediction Report": report_page, "Settings": extra.settings_page,
    "Help & Support": extra.help_page,
}
with st.sidebar:
    st.title("🧭 CareerCast")
    st.write(f"👤 {st.session_state.user}")
    page = st.radio("Menu", list(PAGES))
    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()
PAGES[page]()
