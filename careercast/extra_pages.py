"""Extra pages: Learning Path, Job Recommendations, Interview Preparation,
Certifications, Settings, Help & Support."""
import json
import random

import pandas as pd
import streamlit as st

from . import auth, storage
from .certs import CERTS
from .gap import gap_report
from .interview import GENERAL, QUESTIONS, skill_question
from .jobs import JOB_BY_ID, LOCATIONS, STATUSES, match_jobs
from .recommend import recommend
from .resources import links_markdown
from .taxonomy import CAREER_PROFILES

CAREERS = list(CAREER_PROFILES)


def _user():
    return st.session_state.user


def _need_profile():
    prof = storage.get_profile(_user())
    if not prof:
        st.info("Save your profile first: open 'My Profile' (or analyze a resume and save the skills). "
                "Your matches, skill gaps and roadmap are built from it.")
    return prof


def _default_career(prof):
    saved = storage.list_saved(_user())
    if saved:
        return saved[0]["career"]
    if prof:
        try:
            return recommend(prof["skills"], prof["education"], prof["years_experience"], k=1)[0]["career"]
        except Exception:
            pass
    return CAREERS[0]


# ---------------- Learning Path ----------------
def learning_path_page():
    user = _user()
    st.header("Learning Path")
    prof = _need_profile()
    if not prof:
        return
    career = st.selectbox("Target career", CAREERS, index=CAREERS.index(_default_career(prof)), key="lp_career")
    core = CAREER_PROFILES[career]
    gap = gap_report(prof["skills"], career)
    prog = storage.get_progress(user, career)
    ver = prof["updated_at"]
    st.caption("Work from top to bottom. Tick a skill when you have learned it. "
               "The proof is only a note or link for you. It is not checked.")
    entries = []
    for i, skill in enumerate(core, 1):
        if skill in prof["skills"]:
            st.write(f"✅ **Step {i}: {skill}** (already in your profile)")
            continue
        saved = prog.get(skill, {"done": False, "proof": ""})
        done = st.checkbox(f"Step {i}: {skill}", value=saved["done"], key=f"lp_{career}_{skill}_{ver}")
        st.caption(gap["suggestions"].get(skill, ""))
        st.markdown(links_markdown(skill))
        proof = st.text_input("Proof link or note (optional)", value=saved["proof"],
                              key=f"lp_proof_{career}_{skill}_{ver}")
        entries.append((skill, done, proof))
    have = len([s for s in core if s in prof["skills"]])
    finished = len([e for e in entries if e[1]])
    pct = (have + finished) / len(core)
    st.progress(pct, text=f"Progress: {round(pct * 100)}% ({have + finished} of {len(core)} core skills)")
    c1, c2 = st.columns(2)
    if c1.button("Save progress"):
        for skill, done, proof in entries:
            storage.set_progress(user, career, skill, done, proof)
        st.success("Progress saved.")
    if c2.button("Add finished skills to My Profile"):
        done_skills = [e[0] for e in entries if e[1]]
        if not done_skills:
            st.warning("Tick at least one skill first.")
        else:
            for skill, done, proof in entries:
                storage.set_progress(user, career, skill, done, proof)
            merged = sorted(set(prof["skills"]) | set(done_skills))
            storage.save_profile(user, prof["name"], merged, prof["education"],
                                 prof["years_experience"], prof["certifications"])
            st.toast("Added to your profile.")
            st.rerun()


# ---------------- Job Recommendations ----------------
def jobs_page():
    user = _user()
    st.header("Job Recommendations")
    prof = _need_profile()
    if not prof:
        return
    st.info("These are sample jobs (made up) to show how matching works. Real job feeds are not connected.")
    tab1, tab2 = st.tabs(["Recommended jobs", "My applications"])
    with tab1:
        loc = st.selectbox("Location", ["All"] + LOCATIONS)
        results = match_jobs(prof["skills"], prof["education"], prof["years_experience"], top=10,
                             location=None if loc == "All" else loc)
        if not results:
            st.info("No sample jobs in this location.")
        existing = {a["job_id"]: a["status"] for a in storage.list_applications(user)}
        for r in results:
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"**{r['title']}** at {r['company']} ({r['location']})")
                c1.caption(f"Needs: {', '.join(r['skills'])} | Experience: {r['min_years']}-{r['max_years']} years")
                c2.metric("Match", f"{r['score']:.0%}")
                note = "You have all the required skills." if not r["missing"] else "Missing: " + ", ".join(r["missing"])
                if r["low_experience"]:
                    note += " | Asks for more experience than you have."
                st.write(note)
                status = existing.get(r["id"])
                b1, b2 = st.columns(2)
                if status:
                    b1.write(f"Status: **{status}**")
                elif b1.button("Save job", key=f"js_{r['id']}"):
                    storage.set_application(user, r["id"], "Saved")
                    st.rerun()
                if status != "Applied" and b2.button("Mark as applied", key=f"ja_{r['id']}"):
                    storage.set_application(user, r["id"], "Applied")
                    st.rerun()
    with tab2:
        apps = storage.list_applications(user)
        if not apps:
            st.info("No saved or applied jobs yet. Save jobs from the 'Recommended jobs' tab.")
        else:
            st.bar_chart(pd.Series([a["status"] for a in apps]).value_counts())
        for a in apps:
            job = JOB_BY_ID.get(a["job_id"])
            if not job:
                continue
            with st.container(border=True):
                st.markdown(f"**{job['title']}** at {job['company']} ({job['location']})")
                c1, c2 = st.columns(2)
                status = c1.selectbox("Status", STATUSES, key=f"st_{a['job_id']}",
                                      index=STATUSES.index(a["status"]) if a["status"] in STATUSES else 0)
                notes = c2.text_input("Notes", value=a["notes"], key=f"nt_{a['job_id']}")
                u1, u2 = st.columns(2)
                if u1.button("Update", key=f"up_{a['job_id']}"):
                    storage.set_application(user, a["job_id"], status, notes)
                    st.rerun()
                if u2.button("Remove", key=f"rmj_{a['job_id']}"):
                    storage.remove_application(user, a["job_id"])
                    st.rerun()


# ---------------- Interview Preparation ----------------
def interview_page():
    st.header("Interview Preparation")
    st.caption("Sample questions written for this project. Practice answering out loud.")
    prof = storage.get_profile(_user())
    career = st.selectbox("Career", CAREERS, index=CAREERS.index(_default_career(prof)), key="iv_career")
    tab1, tab2, tab3, tab4 = st.tabs(["Role questions", "My missing skills", "Behavioral", "Practice"])
    with tab1:
        for q, hint in QUESTIONS[career]:
            with st.expander(q):
                st.write("**A good answer includes:** " + hint)
    with tab2:
        if not prof:
            st.info("Save your profile to get questions for your missing skills.")
        else:
            missing = gap_report(prof["skills"], career)["missing"]
            if not missing:
                st.success("You have all the core skills for this career.")
            for skill in missing:
                q, hint = skill_question(skill)
                with st.expander(q):
                    st.write("**A good answer includes:** " + hint)
    with tab3:
        for q, hint in GENERAL:
            with st.expander(q):
                st.write("**A good answer includes:** " + hint)
    with tab4:
        pool = QUESTIONS[career] + GENERAL
        key = f"iv_q_{career}"
        if st.button("New random question") or st.session_state.get(key) is None:
            st.session_state[key] = random.choice(pool)
        q, hint = st.session_state[key]
        st.subheader(q)
        st.text_area("Type your answer here (it is not saved)", height=150, key=f"iv_ans_{career}")
        with st.expander("Show hint"):
            st.write(hint)


# ---------------- Certifications ----------------
def certs_page():
    user = _user()
    st.header("Certifications")
    st.caption("Popular certifications for each career. Availability and exam details change, "
               "so check the provider's website before you plan.")
    prof = storage.get_profile(user)
    career = st.selectbox("Career", CAREERS, index=CAREERS.index(_default_career(prof)), key="cert_career")
    have = {c.lower() for c in (prof["certifications"] if prof else [])}
    missing = set(gap_report(prof["skills"], career)["missing"]) if prof else set()
    for name, provider, level, skills in CERTS[career]:
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.caption(f"{provider} | {level} | Skills: {', '.join(skills)}")
            helps = [s for s in skills if s in missing]
            if helps:
                st.write("Helps with your missing skills: " + ", ".join(helps))
            if name.lower() in have:
                st.write("✅ In your profile")
            elif prof and st.button("I have this certification", key=f"cert_{career}_{name}"):
                storage.save_profile(user, prof["name"], prof["skills"], prof["education"],
                                     prof["years_experience"], prof["certifications"] + [name])
                st.rerun()
    if prof and prof["certifications"]:
        st.subheader("Your certifications")
        st.write(", ".join(prof["certifications"]))
    if not prof:
        st.info("Save your profile to track the certifications you have.")


# ---------------- Settings ----------------
def settings_page():
    user = _user()
    st.header("Settings")
    st.subheader("Change password")
    with st.form("pw_form"):
        old = st.text_input("Current password", type="password")
        new = st.text_input("New password", type="password")
        go = st.form_submit_button("Change password")
    if go:
        ok, msg = auth.change_password(user, old, new)
        (st.success if ok else st.error)(msg)
    st.subheader("Download my data")
    st.download_button("Download my data (JSON)", json.dumps(storage.export_user_data(user), indent=2, default=str),
                       "my_careercast_data.json", "application/json")
    st.subheader("Delete my saved data")
    st.write("This removes your saved profile, history, saved careers, learning progress and applications. "
             "Your login stays.")
    if st.checkbox("I understand this cannot be undone", key="del_ok") and st.button("Delete my saved data"):
        storage.delete_user_data(user)
        st.success("Your saved data was deleted.")
    st.subheader("Delete my account")
    confirm = st.text_input("Type DELETE to confirm", key="acct_confirm")
    if st.button("Delete my account"):
        if confirm == "DELETE":
            storage.delete_user_data(user)
            auth.delete_user(user)
            st.session_state.user = None
            st.rerun()
        else:
            st.error("Type DELETE first.")


# ---------------- Help & Support ----------------
FAQ = [
    ("What resume formats and sizes are supported?",
     "You can upload .txt, .pdf and .docx files, or paste the text. PDFs must contain real text, because scanned "
     "images are not read. The app accepts files up to Streamlit's default limit of 200 MB, but a resume is "
     "normally well under 1 MB. The parser only finds skills from its list of 25 skills."),
    ("How do Learning Path progress and proof work?",
     "The path is built from the skills you are missing for the target career. Tick a skill when you finish it and "
     "press Save progress. The proof box is only a note or link for you. It is not checked. 'Add finished skills "
     "to My Profile' puts the ticked skills in your profile."),
    ("Why does Interview Preparation show sample questions?",
     "The questions were written for this project. They are not copied from real company interviews. There are also "
     "questions made from your missing skills."),
    ("Where do jobs come from and how do I track applications?",
     "The jobs are made-up samples, and there are no real job alerts. The tracker saves your own status (Saved, "
     "Applied, Interview, Offer, Rejected) and notes for these sample jobs."),
    ("How is my account and uploaded data stored?",
     "Your profile, history, saved careers, progress and applications are saved in the file careercast.db in the "
     "project folder on your own computer. Passwords are salted and hashed in users.json. The app does not send your "
     "data to other servers. You can download or delete everything in Settings."),
    ("How are careers recommended?",
     "A model trained on made-up data looks at your skills, education and years of experience and gives each career "
     "a probability. See the Model Comparison page and docs/MODEL_CARD.md for limits."),
]


def help_page():
    user = _user()
    st.header("Help & Support")
    if not storage.get_profile(user):
        st.info("Upload your resume first (Resume Parsing page) or fill 'My Profile' to unlock personalized role "
                "matches, skill gaps and roadmap recommendations.")
    st.subheader("Frequently asked questions")
    for q, a in FAQ:
        with st.expander(q):
            st.write(a)
    st.subheader("Send a request")
    st.caption("This is a demo. Requests are saved on your computer only. No support team receives them.")
    with st.form("support_form"):
        topic = st.selectbox("Topic", ["Resume upload", "Recommendations", "Learning Path", "Jobs",
                                       "Account and data", "Other"])
        msg = st.text_area("Describe the problem")
        sent = st.form_submit_button("Send request")
    if sent:
        if not msg.strip():
            st.error("Please write a message.")
        else:
            storage.add_support_request(user, topic, msg.strip())
            st.success("Request saved.")
    st.subheader("Your recent requests")
    reqs = storage.list_support_requests(user)
    if reqs:
        st.dataframe(pd.DataFrame(reqs).rename(columns={"topic": "Topic", "message": "Message",
                                                        "created_at": "When"}),
                     use_container_width=True, hide_index=True)
    else:
        st.info("No requests yet.")
