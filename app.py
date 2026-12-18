import streamlit as st

from tools.cv_parser import extract_text_from_pdf
from agents.cv_analyzer import analyze_cv
from agents.job_analyzer import analyze_job_description
from tools.skill_matcher import match_skills, get_match_recommendation
from tools.qualification_matcher import match_qualifications
from tools.experience_matcher import match_experiences

st.set_page_config(
    page_title="CareerMate AI | Job Application Assistant",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -------------------- STYLE --------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root {
  --ink:#252B45; --muted:#727B96; --purple:#806DE2; --purple-dark:#6956CC;
  --lav:#F2EFFF; --lav2:#E8E2FF; --blue:#EAF3FF; --line:#E9E7F2;
  --page:#FBFAFF; --white:#FFFFFF; --mint:#EAF8F2;
}
html, body, [class*="css"] {font-family:'Plus Jakarta Sans','Inter',sans-serif;}
.stApp {background:var(--page); color:var(--ink);}
[data-testid="stHeader"] {background:rgba(251,250,255,.92);}
[data-testid="stMainBlockContainer"] {max-width:1220px; padding-top:1rem; padding-bottom:3rem;}
h1,h2,h3,h4,p,label {color:var(--ink);}
p {line-height:1.7;}
a {color:var(--purple-dark)!important;}
/* navbar */
.navbar {display:flex; align-items:center; justify-content:space-between; gap:20px;
  padding:12px 4px 18px; border-bottom:1px solid var(--line); margin-bottom:24px;}
.brand {display:flex; align-items:center; gap:11px; font-size:1.2rem; font-weight:800; letter-spacing:-.5px;}
.brand-icon {width:42px;height:42px;border-radius:14px;background:linear-gradient(135deg,#B9AEFF,#806DE2);
  display:flex;align-items:center;justify-content:center;color:white;font-size:20px;box-shadow:0 8px 18px #806de229;}
.brand-accent {color:var(--purple);}
.nav-hint {font-size:.84rem;color:var(--muted);font-weight:600;}
/* hero */
.hero {position:relative; overflow:hidden; padding:38px 38px; border:1px solid #E7E1FF;
  border-radius:26px; margin:8px 0 30px; background:linear-gradient(112deg,#F0ECFF 0%,#FFFFFF 57%,#EEF5FF 100%);
  box-shadow:0 14px 38px rgba(91,78,157,.07);}
.hero:after {content:""; position:absolute; width:260px;height:260px;border-radius:50%;right:-80px;top:-120px;
  background:rgba(181,169,255,.18);}
.kicker {font-size:.72rem;letter-spacing:1.8px;text-transform:uppercase;font-weight:800;color:var(--purple-dark);margin-bottom:13px;}
.hero-title {font-size:clamp(2rem,4vw,3.25rem);line-height:1.12;letter-spacing:-1.8px;font-weight:800;margin:0 0 16px;color:#292D4A;}
.hero-copy {font-size:1rem;line-height:1.8;color:#68718B;max-width:650px;margin:0 0 22px;}
.hero-art {height:240px;border-radius:22px;background:linear-gradient(145deg,#FFFFFF,#F2F0FF);
  border:1px solid #E5E0FB;box-shadow:0 16px 34px rgba(72,62,130,.10);padding:18px;position:relative;}
.art-top {display:flex;gap:6px;margin-bottom:16px;}
.dot {width:8px;height:8px;border-radius:50%;background:#D8D2F4;}
.art-card {background:#fff;border:1px solid #EEECF7;border-radius:13px;padding:13px;margin-bottom:10px;box-shadow:0 4px 12px #4a46700a;}
.art-label {font-size:.68rem;color:#8991A8;font-weight:700;}
.art-score {font-size:1.7rem;font-weight:800;color:#7865D8;margin-top:3px;}
.art-bar {height:7px;border-radius:20px;background:#EEEAFB;margin-top:9px;overflow:hidden;}
.art-bar span {display:block;width:78%;height:100%;background:linear-gradient(90deg,#A99BFA,#7D69DF);border-radius:20px;}
.art-pill {display:inline-block;background:#F0EDFF;color:#7662D3;padding:5px 9px;border-radius:20px;font-size:.68rem;font-weight:700;margin:4px 3px 0 0;}
/* sections/cards */
.section {margin:34px 0 16px;}
.section-kicker {color:var(--purple-dark);font-size:.72rem;font-weight:800;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:7px;}
.section-title {font-size:1.65rem;letter-spacing:-.7px;font-weight:800;margin:0 0 7px;color:#2D3150;}
.section-desc {color:var(--muted);font-size:.9rem;margin:0 0 18px;}
.feature-card {height:100%;background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;
  box-shadow:0 7px 22px rgba(49,48,88,.035);}
.feature-icon {width:44px;height:44px;border-radius:14px;background:#F0EDFF;display:flex;align-items:center;justify-content:center;font-size:21px;margin-bottom:15px;}
.feature-title {font-size:1rem;font-weight:800;color:#303450;margin-bottom:7px;}
.feature-copy {font-size:.84rem;line-height:1.7;color:#788099;}
.soft-panel {background:#fff;border:1px solid var(--line);border-radius:19px;padding:22px;box-shadow:0 8px 24px rgba(49,48,88,.04);}
.mini-label {font-size:.8rem;font-weight:800;color:#454B68;margin-bottom:5px;}
.mini-copy {font-size:.78rem;color:#858CA1;margin-bottom:12px;}
/* controls */
.stTextArea textarea,.stTextInput input {background:#fff!important;color:#303550!important;border:1px solid #E0DDEC!important;border-radius:12px!important;}
.stTextArea textarea:focus,.stTextInput input:focus {border-color:#A99BFA!important;box-shadow:0 0 0 1px #A99BFA!important;}
[data-testid="stFileUploader"] section {background:#FCFBFF;border:1.5px dashed #BDB3EE;border-radius:14px;}
[data-testid="stFileUploader"] section * {color:#626B85!important;}
.stButton>button {border-radius:12px!important;font-weight:700!important;min-height:43px;}
.stButton>button[kind="primary"] {background:linear-gradient(100deg,#907DEB,#7562D5)!important;border:0!important;color:white!important;box-shadow:0 8px 18px #806de22b;}
.stButton>button[kind="primary"]:hover {background:linear-gradient(100deg,#806DE2,#6956CC)!important;}
.stButton>button:not([kind="primary"]) {background:white!important;border:1px solid #DDD9EC!important;color:#555D78!important;}
div[data-testid="stMetric"] {background:#fff;border:1px solid var(--line);border-radius:15px;padding:17px;box-shadow:0 5px 18px #31305808;}
div[data-testid="stMetricLabel"] {color:#7A8299!important;}
div[data-testid="stMetricValue"] {color:#715ED3!important;font-weight:800;}
[data-testid="stExpander"] {background:#fff;border:1px solid var(--line);border-radius:13px;}
[data-testid="stAlert"] {border-radius:13px;}
hr {border-color:var(--line)!important;margin:25px 0!important;}
.result-heading {font-size:1.08rem;font-weight:800;color:#303550;margin:15px 0 10px;}
.tag {display:inline-block;padding:6px 10px;border-radius:30px;font-size:.75rem;font-weight:700;margin:3px 4px 3px 0;}
.tag-good {background:#E9F7F0;color:#26764F;}
.tag-miss {background:#FFF0F0;color:#B4515B;}
.footer {border-top:1px solid var(--line);margin-top:42px;padding:25px 0 5px;color:#9299AC;font-size:.78rem;text-align:center;}
@media(max-width:760px) {
 [data-testid="stMainBlockContainer"]{padding-left:1rem;padding-right:1rem;}
 .hero{padding:25px 22px;}
 .hero-title{letter-spacing:-1px;}
 .hero-art{margin-top:15px;height:auto;}
 .navbar{align-items:flex-start;flex-direction:column;}
}
</style>
""",
    unsafe_allow_html=True,
)

# -------------------- NAVBAR --------------------
st.markdown(
    """
<div class="navbar">
  <div class="brand"><div class="brand-icon">💼</div><div>CareerMate <span class="brand-accent">AI</span></div></div>
  <div class="nav-hint">Your smarter companion for the next career move</div>
</div>
""",
    unsafe_allow_html=True,
)

# Native in-page links: reliable anchor navigation without a separate page
st.markdown(
    """
<div class="nav-links">
  <a href="#home">Home</a>
  <a href="#features">Features</a>
  <a class="nav-cta" href="#analyze">Analyze CV&nbsp; ↗</a>
</div>
<style>
.nav-links{display:flex;align-items:center;justify-content:flex-end;gap:25px;margin:-8px 0 20px;}
.nav-links a{font-size:.86rem;font-weight:700;text-decoration:none!important;color:#69718B!important;}
.nav-links a:hover{color:#7865D8!important;}
.nav-links .nav-cta{background:#806DE2;color:#fff!important;padding:10px 16px;border-radius:11px;box-shadow:0 7px 16px #806de226;}
@media(max-width:600px){.nav-links{justify-content:flex-start;gap:16px;flex-wrap:wrap;}}
</style>
""",
    unsafe_allow_html=True,
)

# -------------------- HERO --------------------
st.markdown('<div id="home"></div>', unsafe_allow_html=True)
hero_left, hero_right = st.columns([1.18, 0.82], gap="large")
with hero_left:
    st.markdown(
        """
    <div style="padding:20px 0 10px;">
      <div class="kicker">AI-powered job application assistant</div>
      <div class="hero-title">Your next opportunity starts with a stronger CV.</div>
      <p class="hero-copy">Understand how your CV aligns with a job description. Get a clearer view of your skills, qualifications, experience, and areas to improve — all in one place.</p>
    </div>
    """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<a href="#analyze" style="display:inline-block;background:#806DE2;color:#fff!important;text-decoration:none;padding:12px 20px;border-radius:12px;font-weight:800;box-shadow:0 8px 18px #806de22b;">Get Started&nbsp; →</a>',
        unsafe_allow_html=True,
    )
    st.caption("No account required · Upload your CV and start analyzing")
with hero_right:
    st.markdown(
        """
    <div class="hero-art">
      <div class="art-top"><span class="dot"></span><span class="dot"></span><span class="dot"></span></div>
      <div class="art-card">
        <div class="art-label">CAREER MATCH OVERVIEW</div>
        <div class="art-score">78% <span style="font-size:.72rem;color:#8B91A5;font-weight:600;">compatibility</span></div>
        <div class="art-bar"><span></span></div>
      </div>
      <div class="art-card" style="display:flex;justify-content:space-between;gap:10px;">
        <div><div class="art-label">SKILLS DETECTED</div><div style="font-weight:800;color:#454B68;margin-top:4px;">12 skills</div></div>
        <div><div class="art-label">PROFILE STATUS</div><span class="art-pill">Good potential</span></div>
      </div>
      <span class="art-pill">Python</span><span class="art-pill">SQL</span><span class="art-pill">Communication</span>
    </div>
    """,
        unsafe_allow_html=True,
    )

# -------------------- FEATURES --------------------
st.markdown(
    '<div id="features"></div><div class="section"><div class="section-kicker">What you can do</div><div class="section-title">Everything you need to apply with clarity.</div><p class="section-desc">A focused set of AI tools to help you understand your application readiness.</p></div>',
    unsafe_allow_html=True,
)
f1, f2, f3 = st.columns(3, gap="large")
features = [
    (
        "📄",
        "CV Analysis",
        "Extract and review the information in your CV, including education, experience, and skills.",
    ),
    (
        "🎯",
        "Job Matching",
        "Compare your profile with the requirements and preferences in a target job description.",
    ),
    (
        "🧩",
        "Skill Gap Analysis",
        "See which relevant skills are detected and identify areas that may need development.",
    ),
]
for col, item in zip([f1, f2, f3], features):
    with col:
        st.markdown(
            f'<div class="feature-card"><div class="feature-icon">{item[0]}</div><div class="feature-title">{item[1]}</div><div class="feature-copy">{item[2]}</div></div>',
            unsafe_allow_html=True,
        )

# -------------------- ANALYSIS FORM --------------------
st.markdown(
    '<div id="analyze"></div><div class="section"><div class="section-kicker">Get your application insight</div><div class="section-title">Let’s analyze your CV.</div><p class="section-desc">Upload a PDF CV and paste the job description you want to target. CareerMate AI will compare the information and show the results below.</p></div>',
    unsafe_allow_html=True,
)
upload_col, jd_col = st.columns([0.85, 1.15], gap="large")
with upload_col:
    st.markdown(
        '<div class="soft-panel"><div class="mini-label">📄 Your CV</div><div class="mini-copy">Upload your latest CV in PDF format.</div>',
        unsafe_allow_html=True,
    )
    uploaded_cv = st.file_uploader("Upload CV (PDF)", type=["pdf"], key="cv_upload")
    if uploaded_cv:
        st.success(f"Ready: {uploaded_cv.name}")
    st.markdown("</div>", unsafe_allow_html=True)
with jd_col:
    st.markdown(
        '<div class="soft-panel"><div class="mini-label">📋 Job Description</div><div class="mini-copy">Paste the complete job description, including qualifications and skills.</div>',
        unsafe_allow_html=True,
    )
    job_description = st.text_area(
        "Job Description",
        height=205,
        placeholder="Paste the job description here...",
        key="job_description",
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.caption(
    "🔒 Privacy note: Your CV and job description are sent to Groq for AI processing. This prototype does not store CV files in a permanent database."
)
analyze_button = st.button("✦  Analyze my CV", type="primary", use_container_width=True)

if analyze_button:
    if uploaded_cv is None:
        st.warning("Please upload your CV in PDF format first.")
    elif not job_description.strip():
        st.warning("Please enter a job description first.")
    else:
        with st.spinner(
            "CareerMate AI is analyzing your CV and the job description..."
        ):
            try:
                uploaded_cv.seek(0)
                cv_text = extract_text_from_pdf(uploaded_cv)
                if not cv_text:
                    st.error(
                        "We couldn't read text from this PDF. Please use a text-based PDF rather than a scanned image."
                    )
                    st.stop()

                cv_result = analyze_cv(cv_text)
                if isinstance(cv_result, dict) and "error" in cv_result:
                    st.error(cv_result["error"])
                    st.stop()

                job_result = analyze_job_description(job_description)
                if isinstance(job_result, dict) and "error" in job_result:
                    st.error(job_result["error"])
                    st.stop()

                skill_result = match_skills(cv_text, job_result)
                if isinstance(skill_result, dict) and "error" in skill_result:
                    st.error(skill_result["error"])
                    st.stop()
                recommendation = get_match_recommendation(
                    skill_result.get("match_score", 0)
                )

                qualification_result = match_qualifications(cv_text, job_result)
                if (
                    isinstance(qualification_result, dict)
                    and "error" in qualification_result
                ):
                    st.error(qualification_result["error"])
                    st.stop()

                experience_result = match_experiences(cv_text, job_result)
                if isinstance(experience_result, dict) and "error" in experience_result:
                    st.error(experience_result["error"])
                    st.stop()

                st.session_state["analysis_results"] = {
                    "cv_result": cv_result,
                    "job_result": job_result,
                    "skill_result": skill_result,
                    "recommendation": recommendation,
                    "qualification_result": qualification_result,
                    "experience_result": experience_result,
                }
                st.success("Analysis complete. Your results are ready below.")
            except Exception as exc:
                st.error(f"Something went wrong during analysis: {exc}")

# -------------------- RESULTS --------------------
if "analysis_results" in st.session_state:
    results = st.session_state["analysis_results"]
    skill = results["skill_result"]
    qualification = results["qualification_result"]
    experience = results["experience_result"]
    cv_result = results["cv_result"]
    job_result = results["job_result"]

    st.divider()
    st.markdown(
        '<div id="results"></div><div class="section"><div class="section-kicker">Your personalized report</div><div class="section-title">Analysis Results</div><p class="section-desc">A structured overview of how the CV information compares with this job description.</p></div>',
        unsafe_allow_html=True,
    )

    m1, m2, m3 = st.columns(3, gap="medium")
    m1.metric("Compatibility Score", f"{skill.get('match_score', 0):.1f}%")
    m2.metric("Required Skills Match", f"{skill.get('required_score', 0):.1f}%")
    m3.metric("Preferred Skills Match", f"{skill.get('preferred_score', 0):.1f}%")
    st.info(results["recommendation"])

    st.markdown(
        '<div class="result-heading">Qualification overview</div>',
        unsafe_allow_html=True,
    )
    q1, q2 = st.columns(2, gap="large")

    with q1:
        with st.container(border=True):
            edu = qualification.get("education_match")
            st.markdown("**Education Match**")
            if edu is True:
                st.success("Related education field detected.")
            elif edu is False:
                st.error("A matching education field was not detected.")
            else:
                st.warning("Education match could not be verified.")

            st.write(qualification.get("education_message", "-"))
            if qualification.get("education_evidence"):
                st.caption(
                    "Evidence: " + ", ".join(qualification["education_evidence"])
                )
            if qualification.get("education_requirement"):
                st.caption("Job requirement: " + qualification["education_requirement"])

    experiences = experience.get("experiences", [])
    professional_categories = {"Work Experience", "Internship"}
    other_categories = {
        "Organizational Experience",
        "Project Experience",
        "Academic Experience",
    }
    work_experiences = [
        item for item in experiences if item.get("category") in professional_categories
    ]
    other_experiences = [
        item for item in experiences if item.get("category") in other_categories
    ]

    with q2:
        with st.container(border=True):
            st.markdown("**Experience Overview**")
            c1, c2 = st.columns(2)
            c1.metric("Professional", len(work_experiences))
            c2.metric("Other Experience", len(other_experiences))
            st.metric(
                "Relevant to this role",
                experience.get("relevant_experience_count", 0),
            )

            if work_experiences:
                st.success("Work or internship experience detected.")
            else:
                st.info(
                    "No professional work or internship experience was identified "
                    "in the CV."
                )

            st.caption(
                "Organizational, project, and academic experiences are still "
                "recognized and shown separately below."
            )

    st.caption(
        "Note: Education Match evaluates both the education field and student or graduate status based on the information detected in the CV. Unverified information may require manual confirmation."
    )

    st.markdown(
        '<div class="result-heading">Skills Match & Missing Skills</div>',
        unsafe_allow_html=True,
    )
    s1, s2 = st.columns(2, gap="large")
    with s1:
        with st.container(border=True):
            st.markdown("**Matched required skills**")
            matched = skill.get("matched_required", [])
            if matched:
                st.markdown(
                    " ".join(
                        [f'<span class="tag tag-good">{x}</span>' for x in matched]
                    ),
                    unsafe_allow_html=True,
                )
            else:
                st.write("No required skills were detected as a match.")
            st.markdown("**Matched preferred skills**")
            matched_pref = skill.get("matched_preferred", [])
            if matched_pref:
                st.markdown(
                    " ".join(
                        [f'<span class="tag tag-good">{x}</span>' for x in matched_pref]
                    ),
                    unsafe_allow_html=True,
                )
            else:
                st.write("No preferred skills were detected as a match.")
    with s2:
        with st.container(border=True):
            st.markdown("**Missing required skills**")
            missing = skill.get("missing_required", [])
            if missing:
                st.markdown(
                    " ".join(
                        [f'<span class="tag tag-miss">{x}</span>' for x in missing]
                    ),
                    unsafe_allow_html=True,
                )
            else:
                st.success("No missing required skills detected.")
            st.markdown("**Missing preferred skills**")
            missing_pref = skill.get("missing_preferred", [])
            if missing_pref:
                st.markdown(
                    " ".join(
                        [f'<span class="tag tag-miss">{x}</span>' for x in missing_pref]
                    ),
                    unsafe_allow_html=True,
                )
            else:
                st.success("No missing preferred skills detected.")

    st.markdown(
        '<div class="result-heading">Experience Analysis</div>',
        unsafe_allow_html=True,
    )
    st.write(experience.get("summary", "No experience summary is available."))

    if experiences:
        for idx, item in enumerate(experiences, start=1):
            position = item.get("position") or "Experience"
            organization = item.get("organization") or "Organization not specified"
            category = item.get("category") or "Experience"
            relevance = item.get("relevance") or "Not rated"
            title = f"{idx}. {position} · {relevance}"

            with st.expander(title):
                meta1, meta2 = st.columns(2)
                meta1.caption("EXPERIENCE TYPE")
                meta1.write(category)
                meta2.caption("ORGANIZATION")
                meta2.write(organization)

                relevance_key = relevance.lower().replace(" ", "_")
                if relevance == "High":
                    st.success("High relevance to this job")
                elif relevance == "Medium":
                    st.info("Medium relevance to this job")
                elif relevance == "Low":
                    st.warning("Limited relevance to this job")
                else:
                    st.caption("No direct relevance identified for this job")

                st.markdown("**Description**")
                st.write(
                    item.get("description") or "No description provided in the CV."
                )

                st.markdown("**Why this relevance was assigned**")
                st.write(item.get("relevance_reason") or "No explanation provided.")

                st.markdown("**Evidence found in the CV**")
                st.write(item.get("evidence") or "No specific evidence provided.")

                responsibilities = item.get("related_responsibilities") or []
                st.markdown("**Related responsibilities**")
                if responsibilities:
                    for responsibility in responsibilities:
                        st.markdown(f"- {responsibility}")
                else:
                    st.caption(
                        "No job-related responsibilities were explicitly identified."
                    )

                missing_info = item.get("missing_information") or []
                st.markdown("**Information that could strengthen this entry**")
                if missing_info:
                    for detail in missing_info:
                        st.markdown(f"- {detail}")
                else:
                    st.caption("No additional missing information was identified.")
    else:
        st.info("No experience entries were detected in the CV.")

    st.markdown(
        '<div class="result-heading">AI Recommendations</div>', unsafe_allow_html=True
    )
    suggestions = experience.get("improvement_suggestions", [])
    if isinstance(suggestions, str):
        suggestions = [suggestions]
    if suggestions:
        for idx, suggestion in enumerate(suggestions, start=1):
            st.markdown(f"{idx}. {suggestion}")
    else:
        st.info("No additional recommendations are available.")

    st.caption(
        "Use recommendations as guidance only. Include responsibilities, tools, "
        "dates, and achievements in your CV only when they are accurate and "
        "can be supported by your actual experience."
    )

    with st.expander("View detailed CV analysis"):
        if isinstance(cv_result, dict):
            st.json(cv_result)
        else:
            st.write(cv_result)
    with st.expander("View job description analysis"):
        st.write(job_result.get("analysis_text", job_result))
    with st.expander("View skill detection details"):
        st.write(skill.get("cv_skills", []))

# -------------------- FOOTER --------------------
st.markdown(
    """
<div class="footer">
  <div style="font-weight:800;color:#555B77;font-size:.95rem;margin-bottom:6px;">CareerMate <span style="color:#806DE2;">AI</span></div>
  AI-Powered Job Application Assistant<br>
  © 2026 CareerMate AI. Built to help you apply with clarity.
</div>
""",
    unsafe_allow_html=True,
)
