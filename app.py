"""
CareerLens AI — AI-Powered Smart Resume Analyzer & Career Recommendation System
Main Streamlit application.
"""

import os
import sys
from typing import Dict, List

import streamlit as st

st.set_page_config(
    page_title="CareerLens AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.parser import parse_resume
from core.extractor import analyze_resume
from core.matcher import JobMatcher
from core.recommender import analyze_skill_gap, recommend_career_paths, compute_resume_score
from core.report import generate_report
from core.auth import login, register
from core.jobs import get_recommended_jobs, get_jobs_by_skills

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ─────────────────────────────────────────────────────────────────────────────
#  GLOBAL CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Base ── */
[data-testid="stAppViewContainer"] { background: #f0f4ff; }
[data-testid="stHeader"] { background: transparent; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #0f172a 0%, #1e3a8a 60%, #1a56db 100%);
    border-right: 1px solid rgba(255,255,255,0.08);
}
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stSlider label { color: #cbd5e1 !important; }
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 { color: #fff !important; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.08) !important;
    border: 2px dashed rgba(255,255,255,0.4) !important;
    border-radius: 10px !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploader"] * { color: #fff !important; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    background: rgba(255,255,255,0.15) !important;
    border: 1px solid rgba(255,255,255,0.35) !important;
    color: #fff !important;
}

/* ── Top nav bar ── */
.top-bar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 10px 20px 6px 0; margin-bottom: 8px;
}
.top-bar-title {
    font-size: 1.55rem; font-weight: 800; color: #111827;
    display: flex; align-items: center; gap: 10px;
}
.top-bar-user {
    background: #fff; border: 1px solid #e5e7eb;
    border-radius: 999px; padding: 5px 16px 5px 10px;
    display: flex; align-items: center; gap: 8px;
    font-size: 0.85rem; font-weight: 600; color: #374151;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}

/* ── Cards ── */
.metric-card {
    background: #fff; border-radius: 14px; padding: 18px 20px;
    border: 1px solid #e5e7eb; box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    text-align: center; transition: box-shadow .2s;
}
.metric-card:hover { box-shadow: 0 4px 16px rgba(26,86,219,0.12); }
.metric-card .value { font-size: 2rem; font-weight: 800; color: #1a56db; line-height: 1.1; }
.metric-card .label { font-size: 0.75rem; color: #6b7280; margin-top: 4px; font-weight: 600;
    text-transform: uppercase; letter-spacing: .06em; }

/* ── Score ring ── */
.score-ring-wrap { display: flex; flex-direction: column; align-items: center; }
.score-ring-label { font-size: 0.75rem; color: #6b7280; font-weight: 600;
    text-transform: uppercase; letter-spacing: .06em; margin-top: 4px; }

/* ── Job card ── */
.job-card {
    background: #fff; border-radius: 14px; padding: 18px 22px;
    border: 1px solid #e5e7eb; margin-bottom: 14px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
    transition: box-shadow .2s, border-color .2s;
}
.job-card:hover { box-shadow: 0 6px 24px rgba(26,86,219,0.11); border-color: #93c5fd; }
.job-card-title { font-size: 1.05rem; font-weight: 700; color: #111827; margin-bottom: 2px; }
.job-card-company { font-size: 0.88rem; font-weight: 600; color: #1a56db; }
.job-card-meta { font-size: 0.8rem; color: #6b7280; margin: 6px 0 10px; }
.job-badge {
    display: inline-block; padding: 2px 10px; border-radius: 999px;
    font-size: 0.72rem; font-weight: 600; margin: 2px 3px;
}
.badge-blue   { background:#eff6ff; color:#1d4ed8; border:1px solid #bfdbfe; }
.badge-green  { background:#f0fdf4; color:#15803d; border:1px solid #bbf7d0; }
.badge-orange { background:#fff7ed; color:#c2410c; border:1px solid #fed7aa; }
.badge-purple { background:#faf5ff; color:#7e22ce; border:1px solid #e9d5ff; }
.badge-red    { background:#fef2f2; color:#dc2626; border:1px solid #fecaca; }
.badge-gray   { background:#f9fafb; color:#374151; border:1px solid #e5e7eb; }

/* ── Section header ── */
.section-header {
    font-size: 1.08rem; font-weight: 700; color: #111827;
    border-left: 4px solid #1a56db; padding-left: 10px;
    margin: 1.3rem 0 0.7rem;
}

/* ── Skill chips ── */
.skill-chip {
    display:inline-block; background:#eff6ff; color:#1d4ed8;
    border:1px solid #bfdbfe; border-radius:20px;
    padding:3px 11px; font-size:0.76rem; font-weight:500; margin:2px 3px;
}
.skill-chip.missing  { background:#fef2f2; color:#dc2626; border-color:#fecaca; }
.skill-chip.matched  { background:#f0fdf4; color:#16a34a; border-color:#bbf7d0; }
.skill-chip.preferred{ background:#fefce8; color:#ca8a04; border-color:#fde68a; }

/* ── Login page ── */
.login-wrap {
    max-width: 420px; margin: 60px auto 0; padding: 40px 44px;
    background: #fff; border-radius: 20px;
    border: 1px solid #e5e7eb; box-shadow: 0 8px 40px rgba(26,86,219,0.10);
}
.login-logo { text-align:center; font-size:2.8rem; margin-bottom:4px; }
.login-title { text-align:center; font-size:1.6rem; font-weight:800; color:#111827; margin-bottom:2px; }
.login-sub   { text-align:center; font-size:0.88rem; color:#6b7280; margin-bottom:24px; }

/* ── Progress ── */
.stProgress > div > div {
    background: linear-gradient(90deg,#1a56db,#6875f5);
    border-radius: 10px;
}

/* ── Tabs ── */
[data-testid="stTabs"] [data-baseweb="tab"] { font-weight: 600; font-size: 0.9rem; }

/* ── Expander ── */
[data-testid="stExpander"] { border:1px solid #e5e7eb; border-radius:10px; }

/* ── Animated score number ── */
@keyframes countUp { from { opacity:0; transform:scale(0.7); } to { opacity:1; transform:scale(1); } }
.score-anim { animation: countUp .5s ease-out; }

/* ── Live dot ── */
.live-dot {
    display:inline-block; width:8px; height:8px; border-radius:50%;
    background:#22c55e; margin-right:5px;
    animation: pulse 1.6s infinite;
}
@keyframes pulse {
    0%,100%{ box-shadow:0 0 0 0 rgba(34,197,94,.5); }
    50%     { box-shadow:0 0 0 6px rgba(34,197,94,0); }
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────
def _init_state():
    defaults = {
        "logged_in":      False,
        "user":           None,
        "auth_tab":       "Login",
        "resume_text":    None,
        "last_file_id":   None,
        "analysis":       None,
        "matches":        None,
        "gap_analysis":   None,
        "scores":         None,
        "career_paths":   None,
        "selected_job_id":None,
        "report_bytes":   None,
        "live_jobs":      None,
        "job_location":   "Remote",
        "job_type":       "All",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_state()


# ─────────────────────────────────────────────────────────────────────────────
#  CACHED RESOURCES
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Loading job intelligence engine...")
def get_matcher():
    return JobMatcher()


# ─────────────────────────────────────────────────────────────────────────────
#  LOGIN / REGISTER PAGE
# ─────────────────────────────────────────────────────────────────────────────
def page_auth():
    # Center the form with blank columns
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        st.markdown("""
        <div class="login-wrap">
            <div class="login-logo">🎯</div>
            <div class="login-title">CareerLens AI</div>
            <div class="login-sub">AI-Powered Resume Analyzer & Career Advisor</div>
        </div>
        """, unsafe_allow_html=True)

        tab_login, tab_reg = st.tabs(["Sign In", "Create Account"])

        # ── Sign In ──────────────────────────────────────────────────────
        with tab_login:
            with st.form("login_form"):
                uname = st.text_input("Username", placeholder="e.g. demo")
                pwd   = st.text_input("Password", type="password", placeholder="Password")
                submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)
                if submitted:
                    if not uname or not pwd:
                        st.error("Please enter both username and password.")
                    else:
                        ok, user = login(uname, pwd)
                        if ok:
                            st.session_state.logged_in = True
                            st.session_state.user = user
                            st.success(f"Welcome back, **{user['name']}**!")
                            st.rerun()
                        else:
                            st.error("Incorrect username or password.")

            st.markdown("""
            <div style='text-align:center; margin-top:16px;
                        padding:12px 16px; background:#eff6ff;
                        border-radius:10px; border:1px solid #bfdbfe;'>
                <b>Demo credentials</b><br>
                <span style='color:#1d4ed8'>demo / demo123</span> &nbsp;|&nbsp;
                <span style='color:#1d4ed8'>student / student123</span>
            </div>
            """, unsafe_allow_html=True)

        # ── Create Account ───────────────────────────────────────────────
        with tab_reg:
            with st.form("reg_form"):
                r_name  = st.text_input("Full Name",  placeholder="Your name")
                r_email = st.text_input("Email",      placeholder="you@example.com")
                r_user  = st.text_input("Username",   placeholder="At least 3 characters")
                r_pwd   = st.text_input("Password",   type="password", placeholder="At least 6 characters")
                r_pwd2  = st.text_input("Confirm",    type="password", placeholder="Repeat password")
                reg_btn = st.form_submit_button("Create Account", type="primary", use_container_width=True)
                if reg_btn:
                    if r_pwd != r_pwd2:
                        st.error("Passwords don't match.")
                    else:
                        ok, msg = register(r_user, r_pwd, r_name, r_email)
                        if ok:
                            st.success("Account created! You can now sign in.")
                        else:
                            st.error(msg)


# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def score_color(s: float) -> str:
    return "#0e9f6e" if s >= 70 else ("#e3a008" if s >= 40 else "#f05252")


def render_chips(items: list, cls: str = ""):
    if not items:
        return
    st.markdown(
        " ".join(f'<span class="skill-chip {cls}">{x}</span>' for x in items),
        unsafe_allow_html=True,
    )


def metric_card(value, label: str, color: str = "#1a56db"):
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="value" style="color:{color}">{value}</div>'
        f'<div class="label">{label}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _safe_parse(uploaded_file) -> str:
    file_bytes = uploaded_file.getvalue()
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        from core.parser import parse_pdf, clean_text
        raw = parse_pdf(file_bytes)
    elif name.endswith((".docx", ".doc")):
        from core.parser import parse_docx, clean_text
        raw = parse_docx(file_bytes)
    elif name.endswith(".txt"):
        from core.parser import clean_text
        raw = file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError(f"Unsupported file type: {uploaded_file.name}")
    from core.parser import clean_text
    return clean_text(raw)


# ─────────────────────────────────────────────────────────────────────────────
#  SIDEBAR  (shown only when logged in)
# ─────────────────────────────────────────────────────────────────────────────
def render_sidebar():
    user = st.session_state.user or {}
    with st.sidebar:
        # Avatar + user info
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;padding:8px 0 16px;">
            <div style="width:42px;height:42px;border-radius:50%;
                        background:linear-gradient(135deg,#6875f5,#1a56db);
                        display:flex;align-items:center;justify-content:center;
                        font-size:1.2rem;font-weight:800;color:#fff;">
                {(user.get('name','?')[:1]).upper()}
            </div>
            <div>
                <div style="font-weight:700;color:#fff;font-size:0.95rem;">{user.get('name','User')}</div>
                <div style="font-size:0.75rem;color:#94a3b8;">{user.get('email','')}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()
        st.markdown("### Upload Resume")
        st.caption("PDF · DOCX · TXT")

        uploaded = st.file_uploader(
            "Upload",
            type=["pdf", "docx", "txt"],
            label_visibility="collapsed",
            key="resume_uploader",
        )

        if uploaded is not None:
            if uploaded.file_id != st.session_state.last_file_id:
                with st.spinner("Parsing..."):
                    try:
                        text = _safe_parse(uploaded)
                        if not text.strip():
                            st.error("No text extracted. Try a different file.")
                        else:
                            for k in ["analysis","matches","gap_analysis","scores",
                                      "career_paths","report_bytes","selected_job_id","live_jobs"]:
                                st.session_state[k] = None
                            st.session_state.resume_text  = text
                            st.session_state.last_file_id = uploaded.file_id
                    except Exception as e:
                        st.error(f"Error: {e}")
                        return
            if st.session_state.resume_text:
                st.success(f"Loaded: **{uploaded.name}**")
        elif uploaded is None and st.session_state.last_file_id:
            for k in ["resume_text","last_file_id","analysis","matches","gap_analysis",
                      "scores","career_paths","report_bytes","selected_job_id","live_jobs"]:
                st.session_state[k] = None

        st.divider()
        st.markdown("### Settings")
        top_n = st.slider("Top matches", 5, 20, 10, key="top_n")

        st.markdown("**Preferred Location**")
        location = st.text_input(
            "Location", value=st.session_state.job_location,
            placeholder="Remote, India, London…", label_visibility="collapsed",
            key="location_input",
        )
        if location != st.session_state.job_location:
            st.session_state.job_location = location
            st.session_state.live_jobs = None  # re-fetch on change

        job_type = st.selectbox(
            "Job type", ["All", "Full-time", "Internship", "Contract"],
            key="jtype_select",
        )
        if job_type != st.session_state.job_type:
            st.session_state.job_type = job_type
            st.session_state.live_jobs = None

        if st.session_state.resume_text:
            st.divider()
            if st.button("🚀 Analyze Resume", type="primary", use_container_width=True):
                _run_analysis(top_n)

        st.divider()
        if st.button("Sign Out", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

        st.markdown("""
        <div style='font-size:0.72rem;color:#64748b;margin-top:12px;line-height:1.6;'>
        PDF · DOCX · TXT<br>
        TF-IDF Matching · ReportLab<br>
        100% offline analysis
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  ANALYSIS RUNNER
# ─────────────────────────────────────────────────────────────────────────────
def _run_analysis(top_n: int):
    text = st.session_state.resume_text
    if not text:
        st.sidebar.error("No resume loaded.")
        return
    bar = st.sidebar.progress(0, text="Extracting skills...")
    try:
        analysis = analyze_resume(text)
        st.session_state.analysis = analysis
        bar.progress(25, text="Matching jobs...")

        matcher = get_matcher()
        matches = matcher.match(text, analysis["skills"], top_n=top_n)
        st.session_state.matches = matches
        bar.progress(50, text="Career paths...")

        st.session_state.career_paths = recommend_career_paths(matches, matcher.profiles)
        bar.progress(65, text="Skill gap...")

        if matches:
            st.session_state.selected_job_id = matches[0]["profile"]["id"]
            st.session_state.gap_analysis = analyze_skill_gap(
                analysis["skills"], matches[0]["profile"])

        bar.progress(80, text="Scoring...")
        st.session_state.scores = compute_resume_score(
            analysis, matches[0] if matches else None)

        bar.progress(95, text="Fetching live jobs...")
        st.session_state.live_jobs = get_recommended_jobs(
            matches,
            location=st.session_state.job_location,
            job_type=st.session_state.job_type,
        )

        bar.progress(100, text="Done!")
        bar.empty()
        st.sidebar.success("Analysis complete!")
        st.balloons()
    except Exception as e:
        bar.empty()
        st.sidebar.error(f"Error: {e}")
        raise


# ─────────────────────────────────────────────────────────────────────────────
#  SCORE RING  (SVG gauge)
# ─────────────────────────────────────────────────────────────────────────────
def _score_ring(score: float, label: str, size: int = 110) -> str:
    r = 42
    circ = 2 * 3.14159 * r
    filled = circ * (score / 100)
    gap = circ - filled
    c = score_color(score)
    return f"""
    <div class="score-ring-wrap score-anim">
      <svg width="{size}" height="{size}" viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="{r}" fill="none"
                stroke="#f1f5f9" stroke-width="10"/>
        <circle cx="50" cy="50" r="{r}" fill="none"
                stroke="{c}" stroke-width="10"
                stroke-dasharray="{filled:.1f} {gap:.1f}"
                stroke-dashoffset="{circ/4:.1f}"
                stroke-linecap="round"/>
        <text x="50" y="46" text-anchor="middle"
              font-size="18" font-weight="800" fill="{c}">{score:.0f}</text>
        <text x="50" y="60" text-anchor="middle"
              font-size="9" fill="#9ca3af">/100</text>
      </svg>
      <div class="score-ring-label">{label}</div>
    </div>
    """


# ─────────────────────────────────────────────────────────────────────────────
#  JOB CARD RENDERER
# ─────────────────────────────────────────────────────────────────────────────
_TYPE_BADGE = {
    "full-time": "badge-blue",
    "internship": "badge-green",
    "contract": "badge-orange",
    "part time": "badge-purple",
    "part-time": "badge-purple",
}

def _job_card(job: Dict, candidate_skills: List[str] = None):
    jtype = job.get("type","").lower()
    badge_cls = _TYPE_BADGE.get(jtype, "badge-gray")
    tags = job.get("tags", [])
    cskills = set(s.lower() for s in (candidate_skills or []))
    matched_tags = [t for t in tags if t in cskills]
    other_tags   = [t for t in tags if t not in cskills]
    source_badge = (
        '<span class="job-badge badge-green">&#x25CF; Live</span>'
        if job.get("source") == "remotive"
        else '<span class="job-badge badge-gray">Curated</span>'
    )
    salary = job.get("salary", "")
    posted = job.get("posted","")
    posted_str = f" · Posted {posted}" if posted else ""

    matched_html = "".join(
        f'<span class="job-badge badge-green">{t}</span>' for t in matched_tags[:5])
    other_html   = "".join(
        f'<span class="job-badge badge-gray">{t}</span>'  for t in other_tags[:4])

    st.markdown(f"""
    <div class="job-card">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;">
            <div>
                <div class="job-card-title">{job['title']}</div>
                <div class="job-card-company">{job['company']}</div>
            </div>
            <div style="text-align:right;">
                {source_badge}
                <span class="job-badge {badge_cls}">{job.get('type','')}</span>
            </div>
        </div>
        <div class="job-card-meta">
            📍 {job.get('location','')}
            {f'&nbsp;·&nbsp; 💰 {salary}' if salary and salary != "Not disclosed" else ""}
            {posted_str}
        </div>
        <div>
            {matched_html}{other_html}
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_apply, col_save = st.columns([1, 5])
    with col_apply:
        st.link_button("Apply Now", url=job.get("url","#"), type="primary")


# ─────────────────────────────────────────────────────────────────────────────
#  LANDING (before resume uploaded)
# ─────────────────────────────────────────────────────────────────────────────
def _landing():
    st.markdown("""
    <div style="text-align:center;padding:50px 20px 30px;">
        <div style="font-size:4rem;">🎯</div>
        <h1 style="color:#1a56db;font-size:2rem;margin-bottom:6px;">Welcome to CareerLens AI</h1>
        <p style="color:#6b7280;font-size:1rem;max-width:520px;margin:0 auto 28px;">
            Upload your resume in the sidebar to get instant skill extraction,
            job matching, career paths, and live job listings.
        </p>
    </div>
    """, unsafe_allow_html=True)
    cols = st.columns(4)
    feats = [
        ("🔍", "Smart Parsing",    "PDF, DOCX, TXT extracted automatically"),
        ("🧠", "Skill Extraction", "200+ skills from curated taxonomy"),
        ("🎯", "Job Matching",     "TF-IDF matching against 20 career profiles"),
        ("🌐", "Live Jobs",        "Real openings from Remotive + curated list"),
    ]
    for col, (ic, ti, de) in zip(cols, feats):
        with col:
            st.markdown(f"""
            <div class="metric-card" style="text-align:left;padding:20px;">
                <div style="font-size:1.6rem">{ic}</div>
                <div style="font-weight:700;color:#111827;margin:8px 0 4px">{ti}</div>
                <div style="color:#6b7280;font-size:0.82rem">{de}</div>
            </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  TAB: OVERVIEW
# ─────────────────────────────────────────────────────────────────────────────
def tab_overview():
    if not st.session_state.analysis:
        _landing()
        return

    ana    = st.session_state.analysis
    scores = st.session_state.scores or {}
    matches= st.session_state.matches or []
    exp    = ana.get("experience", {})

    # ── KPI row ──────────────────────────────────────────────────────────
    c1,c2,c3,c4,c5 = st.columns(5)
    with c1: metric_card(ana["skill_count"], "Skills Detected")
    with c2: metric_card(ana.get("experience_label","—"), "Prof. Experience")
    with c3: metric_card(len(ana["skill_categories"]), "Skill Categories")
    with c4: metric_card(f"{matches[0]['score']}%" if matches else "—", "Top Match")
    with c5:
        total = scores.get("total", 0)
        st.markdown(_score_ring(total, "Overall Score"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Score breakdown + category bars ──────────────────────────────────
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-header">Score Breakdown</div>', unsafe_allow_html=True)
        q_items = [
            ("Skill Breadth",   scores.get("skill_breadth",0),   25),
            ("Skill Diversity", scores.get("skill_diversity",0), 15),
            ("Completeness",    scores.get("completeness",0),    10),
            ("Exp. Density",    scores.get("experience_density",0),10),
        ]
        c_items = [
            ("Req. Skill Match", scores.get("req_skill_match",0), 25),
            ("Pref. Skill Match",scores.get("pref_skill_match",0),10),
            ("Exp. Level Fit",   scores.get("exp_level_fit",0),    5),
        ]
        all_items  = q_items + c_items
        bar_labels = [i[0] for i in all_items]
        bar_pcts   = [round(i[1]/i[2]*100) if i[2] else 0 for i in all_items]
        bar_hover  = [f"{i[0]}: {i[1]:.1f}/{i[2]} pts" for i in all_items]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=bar_pcts[:len(q_items)], y=bar_labels[:len(q_items)],
            orientation="h", name="Resume Quality", marker_color="#6875f5",
            text=[f"{p}%" for p in bar_pcts[:len(q_items)]],
            textposition="outside",
            hovertext=bar_hover[:len(q_items)], hoverinfo="text",
        ))
        fig.add_trace(go.Bar(
            x=bar_pcts[len(q_items):], y=bar_labels[len(q_items):],
            orientation="h", name="Job Compatibility", marker_color="#1a56db",
            text=[f"{p}%" for p in bar_pcts[len(q_items):]],
            textposition="outside",
            hovertext=bar_hover[len(q_items):], hoverinfo="text",
        ))
        fig.add_shape(type="line",
            x0=0,x1=120,y0=len(q_items)-.5,y1=len(q_items)-.5,
            line=dict(color="#e5e7eb",width=1.5,dash="dot"))
        q = scores.get("quality_score",0)
        c = scores.get("compatibility_score",0)
        fig.update_layout(
            height=320, margin=dict(l=0,r=50,t=30,b=10),
            xaxis=dict(range=[0,130],showgrid=False,zeroline=False,showticklabels=False),
            yaxis=dict(autorange="reversed"),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            showlegend=True, legend=dict(orientation="h",y=1.1,x=0),
            title=dict(text=f"Quality {q}/60  ·  Compatibility {c}/40",
                       font=dict(size=11,color="#6b7280"),x=0),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-header">Skills by Category</div>', unsafe_allow_html=True)
        skill_cats = ana.get("skill_categories", {})
        if skill_cats:
            cat_names  = list(skill_cats.keys())
            cat_counts = [len(v) for v in skill_cats.values()]
            fig2 = px.bar(x=cat_counts, y=cat_names, orientation="h",
                          color=cat_counts, color_continuous_scale=["#bfdbfe","#1a56db"],
                          labels={"x":"Skills","y":""})
            fig2.update_coloraxes(showscale=False)
            fig2.update_traces(text=cat_counts, textposition="outside")
            fig2.update_layout(height=320, margin=dict(l=0,r=40,t=10,b=10),
                               xaxis=dict(showgrid=False), yaxis=dict(autorange="reversed"),
                               plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig2, use_container_width=True)

    # ── Experience breakdown ──────────────────────────────────────────────
    st.markdown('<div class="section-header">Experience Breakdown</div>', unsafe_allow_html=True)
    _render_experience_panel(exp)

    # ── Sections + Education ──────────────────────────────────────────────
    cc, cd = st.columns(2)
    with cc:
        st.markdown('<div class="section-header">Detected Sections</div>', unsafe_allow_html=True)
        sections = ana.get("sections",[])
        render_chips(sections) if sections else st.info("No standard sections detected.")
    with cd:
        st.markdown('<div class="section-header">Education</div>', unsafe_allow_html=True)
        edu = ana.get("education",[])
        render_chips(edu,"matched") if edu else st.info("No degree info detected.")

    # ── All skills with search ────────────────────────────────────────────
    st.markdown('<div class="section-header">All Extracted Skills</div>', unsafe_allow_html=True)
    all_skills = ana.get("skills",[])
    if all_skills:
        search_q = st.text_input("Filter skills", placeholder="Type to filter...",
                                 label_visibility="collapsed", key="skill_search")
        display = [s for s in all_skills if search_q.lower() in s.lower()] if search_q else all_skills
        render_chips(display)
        st.caption(f"Showing {len(display)} of {len(all_skills)} skills")
    else:
        st.warning("No skills detected. Ensure your resume clearly lists technical skills.")

    # ── Radar chart ───────────────────────────────────────────────────────
    if len(skill_cats) >= 3:
        st.markdown('<div class="section-header">Skill Profile Radar</div>', unsafe_allow_html=True)
        expected = {"Programming Languages":10,"AI & Machine Learning":12,
                    "Data & Analytics":10,"Web & APIs":10,"Cloud & DevOps":10,
                    "Security":8,"Mobile":5,"Architecture & Design":8,
                    "Design & Product":8,"Leadership & Process":8}
        rc = [c for c in skill_cats if c in expected][:8]
        rv = [min(len(skill_cats[c])/expected.get(c,5)*100,100) for c in rc]
        if len(rc) >= 3:
            rc2, rv2 = rc+[rc[0]], rv+[rv[0]]
            fig3 = go.Figure(go.Scatterpolar(
                r=rv2,theta=rc2,fill="toself",
                fillcolor="rgba(26,86,219,0.14)",
                line=dict(color="#1a56db",width=2)))
            fig3.update_layout(
                polar=dict(radialaxis=dict(visible=True,range=[0,100],showticklabels=False),
                           angularaxis=dict(tickfont=dict(size=10))),
                showlegend=False,height=320,
                margin=dict(l=60,r=60,t=20,b=20),
                paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig3, use_container_width=True)


def _render_experience_panel(exp: Dict):
    if not exp:
        st.info("Experience data not available.")
        return
    if not exp.get("detected"):
        st.info("No employment entries with explicit dates found. Professional experience shown as 'Not detected'.")
        return
    ft_years  = exp.get("full_time_years",0)
    ft_months = exp.get("full_time_months",0)
    int_mo    = exp.get("internship_months",0)
    pt_mo     = exp.get("part_time_months",0)
    entries   = exp.get("entries",[])
    expl      = exp.get("explanation","")

    c1,c2,c3 = st.columns(3)
    with c1:
        lbl = f"{int(ft_years)} yr {int(ft_months%12)} mo" if ft_months>=12 else f"{int(ft_months)} mo"
        st.metric("Full-time", lbl, help="Education & projects excluded; overlapping jobs merged.")
    with c2:
        st.metric("Internship", f"{int(int_mo)} mo" if int_mo else "None")
    with c3:
        st.metric("Part-time/Contract", f"{int(pt_mo)} mo" if pt_mo else "None")

    if entries:
        from datetime import date as _d
        today = _d.today()
        rows = [{
            "Type": {"full_time":"Full-time","internship":"Internship","part_time":"Part-time"}.get(e.entry_type,e.entry_type),
            "Start": e.start.strftime("%b %Y"),
            "End": "Present" if e.end >= today.replace(day=1) else e.end.strftime("%b %Y"),
            "Duration": f"{int(e.duration_months)} mo",
            "Entry": e.raw_line[:90] + ("..." if len(e.raw_line)>90 else ""),
        } for e in entries]
        with st.expander("Employment entries used in calculation", expanded=True):
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            if ft_months > 0:
                st.caption(f"Full-time total (after merging overlaps): **{int(ft_months)} months ({ft_years:.1f} yrs)**")
    if expl:
        with st.expander("Audit trail"):
            st.code(expl, language=None)


# ─────────────────────────────────────────────────────────────────────────────
#  TAB: JOB MATCHES
# ─────────────────────────────────────────────────────────────────────────────
def tab_matches():
    matches = st.session_state.matches
    if not matches:
        st.info("👈 Upload a resume and click **Analyze Resume**.")
        return
    analysis = st.session_state.analysis

    st.markdown('<div class="section-header">Match Score Overview</div>', unsafe_allow_html=True)
    df = pd.DataFrame([{
        "Role": m["profile"]["title"],
        "Score": m["score"],
        "Category": m["profile"]["category"],
        "Required": f"{len(m['matched_required'])}/{m['total_required']}",
    } for m in matches])

    fig = px.bar(df, x="Score", y="Role", orientation="h",
                 color="Score",
                 color_continuous_scale=[[0,"#f05252"],[.4,"#e3a008"],[.7,"#0e9f6e"],[1,"#0e9f6e"]],
                 range_color=[0,100], hover_data=["Category","Required"])
    fig.update_coloraxes(showscale=False)
    fig.add_vline(x=60, line_dash="dash", line_color="#0e9f6e",
                  annotation_text="Good fit", annotation_position="top right")
    fig.add_vline(x=35, line_dash="dash", line_color="#e3a008",
                  annotation_text="Potential", annotation_position="top right")
    fig.update_traces(text=[f"{s}%" for s in df["Score"]], textposition="outside")
    fig.update_layout(height=max(300, len(matches)*36+60),
                      margin=dict(l=0,r=40,t=10,b=10),
                      xaxis=dict(range=[0,120]), yaxis=dict(autorange="reversed"),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

    # ── Category filter ───────────────────────────────────────────────────
    all_cats = sorted({m["profile"]["category"] for m in matches})
    sel_cat  = st.selectbox("Filter by category", ["All"] + all_cats, key="match_cat_filter")
    visible  = [m for m in matches if sel_cat=="All" or m["profile"]["category"]==sel_cat]

    # ── Gap selector ──────────────────────────────────────────────────────
    st.markdown('<div class="section-header">Job Match Details</div>', unsafe_allow_html=True)
    opts = {m["profile"]["title"]: m["profile"]["id"] for m in visible}
    sel_title = st.selectbox("Select role to view skill gap", list(opts.keys()), key="gap_sel")
    if sel_title:
        sel_id = opts[sel_title]
        sel_m  = next((m for m in visible if m["profile"]["id"]==sel_id), None)
        if sel_m and sel_id != st.session_state.selected_job_id:
            st.session_state.gap_analysis   = analyze_skill_gap(analysis["skills"], sel_m["profile"])
            st.session_state.selected_job_id= sel_id

    for match in visible:
        profile = match["profile"]
        score   = match["score"]
        c       = score_color(score)
        star    = "★ " if profile["id"]==st.session_state.selected_job_id else ""
        with st.expander(f"{star}{profile['title']} — {score}% · {profile['category']}",
                         expanded=(score==visible[0]["score"])):
            col1,col2,col3 = st.columns([2,2,1])
            with col1:
                st.markdown(f"**{profile['title']}**")
                st.caption(profile["description"])
                st.markdown(f"💰 **{profile['avg_salary']}**")
                st.markdown(f"📈 Growth: **{profile['growth']}** · Level: **{profile['experience_level']}**")
            with col2:
                st.markdown("**Matched skills**")
                render_chips(match["matched_required"],"matched")
                st.markdown("**Missing skills**")
                if match["missing_required"]:
                    render_chips(match["missing_required"],"missing")
                else:
                    st.success("No required skills missing!")
            with col3:
                st.markdown(_score_ring(score,"Match"), unsafe_allow_html=True)
                st.markdown(f"""
                <div style="text-align:center;font-size:1.1rem;font-weight:700;color:#1a56db;margin-top:8px;">
                    {len(match['matched_required'])}/{match['total_required']}
                </div>
                <div style="text-align:center;font-size:0.75rem;color:#6b7280;">Required Skills</div>
                """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  TAB: CAREER PATH
# ─────────────────────────────────────────────────────────────────────────────
def tab_career():
    paths = st.session_state.career_paths
    gap   = st.session_state.gap_analysis
    if not paths:
        st.info("👈 Upload a resume and click **Analyze Resume**.")
        return

    st.markdown('<div class="section-header">Recommended Career Paths</div>', unsafe_allow_html=True)
    for i, rec in enumerate(paths):
        col1, col2 = st.columns([3,1])
        with col1:
            st.markdown(f"### {i+1}. {rec['starting_role']}")
            st.caption(rec["rationale"])
            path_html = ""
            for j, step in enumerate(rec["path"]):
                arrow = " &rarr; " if j < len(rec["path"])-1 else ""
                g_ico = {"Very High":"🚀","High":"📈","Medium":"➡️"}.get(step.get("growth",""),"")
                path_html += f'<span class="skill-chip">{g_ico} {step["title"]}</span>{arrow}'
            st.markdown(path_html, unsafe_allow_html=True)
            with st.expander("Path details"):
                for step in rec["path"]:
                    st.markdown(f"**{step['title']}** — {step['category']}")
                    st.caption(step["description"])
                    st.markdown(f"💰 {step['avg_salary']} · Growth: **{step['growth']}**")
                    st.divider()
        with col2:
            st.markdown(_score_ring(rec["match_score"],"Match"), unsafe_allow_html=True)
        st.markdown("---")

    if not gap:
        return

    st.markdown(f'<div class="section-header">Skill Gap — {gap["job_title"]}</div>',
                unsafe_allow_html=True)
    r1,r2,r3 = st.columns(3)
    with r1: metric_card(f"{gap['readiness_pct']}%","Role Readiness",
                         score_color(gap["readiness_pct"]))
    with r2: metric_card(len(gap["missing_required"]),"Missing Required","#f05252")
    with r3: metric_card(len(gap["missing_preferred"]),"Missing Preferred","#e3a008")

    st.progress(gap["readiness_pct"]/100,
                text=f"Readiness: {gap['readiness_pct']}%")

    la, lb = st.columns(2)
    with la:
        st.markdown("**Missing Required** (High Priority)")
        render_chips(gap["missing_required"],"missing") if gap["missing_required"] else st.success("All required skills present!")
        st.markdown("**Missing Preferred** (Medium Priority)")
        render_chips(gap["missing_preferred"],"preferred") if gap["missing_preferred"] else st.success("All preferred skills present!")
    with lb:
        st.markdown("**Matched Required**")
        render_chips(gap["matched_required"],"matched") if gap["matched_required"] else st.warning("No required skills matched yet.")
        st.markdown("**Matched Preferred**")
        render_chips(gap["matched_preferred"],"matched")

    gap_items = gap.get("gap_items",[])
    if gap_items:
        st.markdown('<div class="section-header">Learning Resources</div>', unsafe_allow_html=True)
        for item in gap_items[:8]:
            icon = "🔴" if item["priority"]=="High" else "🟡"
            with st.expander(f"{icon} {item['skill'].title()} — {item['priority']} Priority"):
                for res in item["resources"]:
                    st.markdown(f"- {res}")


# ─────────────────────────────────────────────────────────────────────────────
#  TAB: LIVE JOBS
# ─────────────────────────────────────────────────────────────────────────────
def tab_live_jobs():
    analysis = st.session_state.analysis
    matches  = st.session_state.matches or []

    if not analysis:
        st.info("👈 Upload a resume and click **Analyze Resume** to see personalised job listings.")
        return

    # ── Controls bar ─────────────────────────────────────────────────────
    st.markdown('<div class="section-header">Job Listings</div>', unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns([2,1.5,1.5,1])
    with c1:
        location = st.text_input("Location", value=st.session_state.job_location,
                                 placeholder="Remote, India, London…", key="jobs_loc_field")
        if location != st.session_state.job_location:
            st.session_state.job_location = location
            st.session_state.live_jobs    = None
    with c2:
        jtype = st.selectbox("Type", ["All","Full-time","Internship","Contract"],
                             key="jobs_type_field")
        if jtype != st.session_state.job_type:
            st.session_state.job_type  = jtype
            st.session_state.live_jobs = None
    with c3:
        cats = ["All"] + sorted({m["profile"]["category"] for m in matches})
        cat_filter = st.selectbox("Category", cats, key="jobs_cat_filter")
    with c4:
        st.write("")
        st.write("")
        if st.button("Refresh Jobs", use_container_width=True):
            st.session_state.live_jobs = None

    # ── Fetch / cache jobs ────────────────────────────────────────────────
    if st.session_state.live_jobs is None:
        with st.spinner("Fetching live jobs..."):
            st.session_state.live_jobs = get_recommended_jobs(
                matches,
                location=st.session_state.job_location,
                job_type=st.session_state.job_type,
                max_results=40,
            )

    jobs = st.session_state.live_jobs or []

    # Category filter
    if cat_filter != "All":
        jobs = [j for j in jobs if cat_filter.lower() in j.get("category","").lower()]

    # Skill-match filter toggle
    candidate_skills = analysis.get("skills", [])
    show_matched_only = st.toggle("Show only skill-matched jobs", value=False, key="jobs_match_toggle")
    if show_matched_only:
        skill_set = set(s.lower() for s in candidate_skills)
        jobs = [j for j in jobs if any(t in skill_set for t in j.get("tags",[]))]

    # ── Summary row ───────────────────────────────────────────────────────
    live_count    = sum(1 for j in jobs if j.get("source")=="remotive")
    curated_count = sum(1 for j in jobs if j.get("source")!="remotive")
    s1,s2,s3 = st.columns(3)
    with s1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="value">{len(jobs)}</div>
            <div class="label">Total Listings</div>
        </div>""", unsafe_allow_html=True)
    with s2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="value" style="color:#22c55e;font-size:1.5rem;">
                <span class="live-dot"></span>{live_count}
            </div>
            <div class="label">Live (Remotive)</div>
        </div>""", unsafe_allow_html=True)
    with s3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="value">{curated_count}</div>
            <div class="label">Curated</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if not jobs:
        st.warning("No jobs found for the current filters. Try a different location or type.")
        return

    # ── Job list ──────────────────────────────────────────────────────────
    # Sort options
    sort_by = st.radio("Sort by", ["Relevance","A–Z"],
                       horizontal=True, key="jobs_sort")
    if sort_by == "A–Z":
        jobs = sorted(jobs, key=lambda j: j["title"])

    for job in jobs:
        _job_card(job, candidate_skills)


# ─────────────────────────────────────────────────────────────────────────────
#  TAB: PDF REPORT
# ─────────────────────────────────────────────────────────────────────────────
def tab_report():
    if not st.session_state.analysis:
        st.info("👈 Upload a resume and click **Analyze Resume** first.")
        return

    st.markdown('<div class="section-header">Generate PDF Report</div>', unsafe_allow_html=True)
    st.markdown("""
Your report includes **Score Breakdown · Skills Inventory · Top Job Matches ·
Skill Gap Analysis · Career Path Recommendations**.
    """)
    col1, col2 = st.columns([1,2])
    with col1:
        if st.button("Generate Report", type="primary", use_container_width=True):
            with st.spinner("Building report..."):
                try:
                    pdf = generate_report(
                        analysis=st.session_state.analysis,
                        matches=st.session_state.matches or [],
                        gap_analysis=st.session_state.gap_analysis,
                        scores=st.session_state.scores or {},
                        career_paths=st.session_state.career_paths or [],
                    )
                    st.session_state.report_bytes = pdf
                    st.success("Report ready!")
                except Exception as e:
                    st.error(f"Failed: {e}")
        if st.session_state.report_bytes:
            st.download_button(
                "Download PDF",
                data=st.session_state.report_bytes,
                file_name="careerlens_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
    with col2:
        s = st.session_state.scores
        m = st.session_state.matches or []
        g = st.session_state.gap_analysis
        if s:
            st.markdown("**Preview**")
            rows = {
                "Total Score":     f"{s.get('total',0)}/100",
                "Quality Score":   f"{s.get('quality_score',0)}/60",
                "Compat. Score":   f"{s.get('compatibility_score',0)}/40",
                "Skills Found":    str(st.session_state.analysis.get("skill_count",0)),
                "Top Match":       m[0]["profile"]["title"] if m else "—",
                "Role Readiness":  f"{g['readiness_pct']}%" if g else "—",
            }
            for k,v in rows.items():
                st.markdown(f"**{k}:** {v}")


# ─────────────────────────────────────────────────────────────────────────────
#  TAB: RAW TEXT
# ─────────────────────────────────────────────────────────────────────────────
def tab_raw():
    text = st.session_state.resume_text
    if not text:
        st.info("👈 Upload a resume to view extracted text.")
        return
    st.markdown('<div class="section-header">Extracted Resume Text</div>', unsafe_allow_html=True)
    st.caption(f"{len(text):,} chars · {len(text.split()):,} words")
    st.text_area("", value=text, height=550, disabled=True, label_visibility="collapsed")


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    if not st.session_state.logged_in:
        page_auth()
        return

    render_sidebar()

    # ── Top bar ───────────────────────────────────────────────────────────
    user = st.session_state.user or {}
    st.markdown(f"""
    <div class="top-bar">
        <div class="top-bar-title">
            <span>🎯</span>
            <span>CareerLens AI</span>
            <span style="font-size:0.85rem;font-weight:400;color:#6b7280;">
                AI-Powered Resume Analyzer
            </span>
        </div>
        <div class="top-bar-user">
            <span style="width:28px;height:28px;border-radius:50%;
                         background:linear-gradient(135deg,#6875f5,#1a56db);
                         display:inline-flex;align-items:center;justify-content:center;
                         font-size:0.85rem;font-weight:800;color:#fff;">
                {(user.get('name','?')[:1]).upper()}
            </span>
            {user.get('name','User')}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────
    t1,t2,t3,t4,t5,t6 = st.tabs([
        "📊 Overview",
        "🎯 Job Matches",
        "🗺️ Career Path",
        "🌐 Live Jobs",
        "📄 PDF Report",
        "📝 Raw Text",
    ])
    with t1: tab_overview()
    with t2: tab_matches()
    with t3: tab_career()
    with t4: tab_live_jobs()
    with t5: tab_report()
    with t6: tab_raw()


if __name__ == "__main__":
    main()
