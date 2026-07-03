"""
AI Interview Coach — Streamlit Frontend
A multi-stage interview preparation application.
"""

import streamlit as st
import requests
import json
import time
import os
from dotenv import load_dotenv

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(_ROOT, ".env"))

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8001")

# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────

st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #0f1117; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: #1e2130;
        border: 1px solid #2d3154;
        border-radius: 12px;
        padding: 16px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #161824;
        border-right: 1px solid #2d3154;
    }

    /* Score badge */
    .score-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 14px;
    }
    .score-good { background: #1a3a2a; color: #4ade80; border: 1px solid #4ade80; }
    .score-ok   { background: #3a3010; color: #fbbf24; border: 1px solid #fbbf24; }
    .score-poor { background: #3a1010; color: #f87171; border: 1px solid #f87171; }

    /* Question card */
    .question-card {
        background: #1e2130;
        border-left: 4px solid #6366f1;
        border-radius: 8px;
        padding: 16px 20px;
        margin: 12px 0;
    }

    /* Category pill */
    .category-pill {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
        background: #2d3154;
        color: #a5b4fc;
        margin-bottom: 8px;
    }

    /* Progress bar label */
    .progress-label {
        font-size: 13px;
        color: #94a3b8;
        margin-bottom: 4px;
    }

    /* Feedback card */
    .feedback-card {
        background: #1a1e2e;
        border: 1px solid #2d3154;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }

    /* Week card */
    .week-card {
        background: #1a1e2e;
        border: 1px solid #2d3154;
        border-radius: 12px;
        padding: 20px;
        margin: 12px 0;
    }

    /* Hide Streamlit default menu */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    /* Button styling */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ─── Session State Init ───────────────────────────────────────────────────────

def init_session():
    defaults = {
        "page": "home",
        "session_id": None,
        "resume_data": None,
        "jd_data": None,
        "gap_data": None,
        "questions": [],
        "questions_categorized": {},
        "current_q_index": 0,
        "answers": {},          # {index: {"answer": ..., "evaluation": ...}}
        "interview_done": False,
        "performance": None,
        "study_plan": None,
        "company_name": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()


# ─── Helpers ─────────────────────────────────────────────────────────────────

def score_color_class(score: float) -> str:
    if score >= 7.5:
        return "score-good"
    elif score >= 5:
        return "score-ok"
    return "score-poor"


def verdict_emoji(verdict: str) -> str:
    mapping = {"Good": "✅", "Needs Improvement": "⚠️", "Poor": "❌"}
    return mapping.get(verdict, "•")


def category_label(cat: str) -> str:
    mapping = {
        "easy": "🟢 Easy",
        "medium": "🟡 Medium",
        "hard": "🔴 Hard",
        "coding": "💻 Coding",
        "behavioral": "🤝 Behavioral",
        "project_based": "📁 Project",
    }
    return mapping.get(cat, cat.title())


def api_post(endpoint: str, **kwargs):
    try:
        resp = requests.post(f"{BACKEND_URL}{endpoint}", timeout=120, **kwargs)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend. Make sure the FastAPI server is running on port 8001.")
        return None
    except Exception as e:
        st.error(f"API Error: {e}")
        return None


def api_get(endpoint: str):
    try:
        resp = requests.get(f"{BACKEND_URL}{endpoint}", timeout=60)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend.")
        return None
    except Exception as e:
        st.error(f"API Error: {e}")
        return None


# ─── Sidebar ─────────────────────────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown("## 🎯 AI Interview Coach")
        st.markdown("---")

        pages = {
            "🏠 Home": "home",
            "📊 Analysis": "analysis",
            "🎤 Mock Interview": "interview",
            "📈 Performance": "performance",
            "📚 Study Plan": "study_plan",
        }

        for label, page in pages.items():
            is_active = st.session_state.page == page
            disabled = page != "home" and not st.session_state.session_id
            if st.button(
                label,
                key=f"nav_{page}",
                use_container_width=True,
                disabled=disabled,
                type="primary" if is_active else "secondary",
            ):
                st.session_state.page = page
                st.rerun()

        if st.session_state.session_id:
            st.markdown("---")
            st.markdown("**Session Info**")
            st.caption(f"ID: `{st.session_state.session_id[:8]}...`")
            total = len(st.session_state.questions)
            answered = len(st.session_state.answers)
            st.caption(f"Progress: {answered}/{total} questions")
            st.progress(answered / total if total > 0 else 0)

        st.markdown("---")
        st.caption("Built with FastAPI + Groq + ChromaDB")


# ─── Page: Home ──────────────────────────────────────────────────────────────

def page_home():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style='text-align:center; padding: 40px 0 20px'>
            <h1 style='font-size:48px; margin-bottom:8px'>🎯 AI Interview Coach</h1>
            <p style='color:#94a3b8; font-size:18px'>
                Upload your resume and job description.<br>
                Get personalized questions, mock interview, and a study plan.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Feature cards
        feat_col1, feat_col2, feat_col3, feat_col4 = st.columns(4)
        features = [
            ("🔍", "Gap Analysis", "See exactly how your profile matches the JD"),
            ("❓", "Smart Questions", "AI generates personalized interview questions"),
            ("🤖", "Mock Interview", "Practice with an AI interviewer"),
            ("📚", "Study Plan", "4-week roadmap to close skill gaps"),
        ]
        for col, (icon, title, desc) in zip([feat_col1, feat_col2, feat_col3, feat_col4], features):
            with col:
                st.markdown(f"""
                <div style='background:#1e2130;border:1px solid #2d3154;border-radius:12px;padding:20px;text-align:center;'>
                    <div style='font-size:32px'>{icon}</div>
                    <div style='font-weight:700;margin:8px 0 4px'>{title}</div>
                    <div style='color:#94a3b8;font-size:13px'>{desc}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 📁 Upload Your Documents")

        with st.form("upload_form"):
            col_a, col_b = st.columns(2)
            with col_a:
                resume_file = st.file_uploader(
                    "📄 Resume (PDF or DOCX)",
                    type=["pdf", "docx", "txt"],
                    help="Upload your resume in PDF or DOCX format",
                )
            with col_b:
                jd_file = st.file_uploader(
                    "📋 Job Description (PDF, DOCX, or TXT)",
                    type=["pdf", "docx", "txt"],
                    help="Upload or paste the job description",
                )

            company = st.text_input(
                "🏢 Company Name (optional)",
                placeholder="e.g. Google, Infosys, Zoho...",
            )

            submit = st.form_submit_button("🚀 Analyze & Generate Questions", use_container_width=True, type="primary")

        if submit:
            if not resume_file or not jd_file:
                st.warning("Please upload both your resume and the job description.")
            else:
                with st.spinner("🤖 Agents are analyzing your documents... (this takes ~30–60 seconds)"):
                    progress_bar = st.progress(0)
                    status = st.empty()

                    status.text("📄 Parsing documents...")
                    progress_bar.progress(10)

                    files = {
                        "resume": (resume_file.name, resume_file.getvalue(), resume_file.type),
                        "job_description": (jd_file.name, jd_file.getvalue(), jd_file.type),
                    }
                    data = {"company_name": company}

                    status.text("🔍 Running Resume Analysis Agent...")
                    progress_bar.progress(25)

                    result = api_post("/api/upload-and-analyze", files=files, data=data)

                    if result:
                        status.text("✅ Analysis complete!")
                        progress_bar.progress(100)

                        st.session_state.session_id = result["session_id"]
                        st.session_state.resume_data = result["resume_data"]
                        st.session_state.jd_data = result["jd_data"]
                        st.session_state.gap_data = result["gap_data"]
                        st.session_state.questions = result["questions"]
                        st.session_state.questions_categorized = result["questions_categorized"]
                        st.session_state.company_name = company

                        time.sleep(0.5)
                        st.session_state.page = "analysis"
                        st.rerun()


# ─── Page: Analysis ──────────────────────────────────────────────────────────

def page_analysis():
    st.markdown("# 📊 Profile Analysis")

    resume = st.session_state.resume_data or {}
    jd = st.session_state.jd_data or {}
    gap = st.session_state.gap_data or {}

    # Match score hero
    score = gap.get("match_score", 0)
    score_class = "score-good" if score >= 75 else ("score-ok" if score >= 50 else "score-poor")
    st.markdown(f"""
    <div style='text-align:center;padding:30px;background:#1e2130;border-radius:16px;margin-bottom:24px;border:1px solid #2d3154'>
        <div style='font-size:64px;font-weight:800;color:{"#4ade80" if score>=75 else "#fbbf24" if score>=50 else "#f87171"}'>{score}%</div>
        <div style='font-size:18px;color:#94a3b8;margin-top:4px'>Resume–JD Match Score</div>
        <div style='font-size:14px;color:#64748b;margin-top:8px'>
            {resume.get("name", "Candidate")} → {jd.get("job_title", "Role")} at {jd.get("company", "Company")}
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["👤 Resume Profile", "📋 Job Requirements", "📈 Gap Analysis", "❓ Questions"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### 💪 Skills")
            skills = resume.get("skills", [])
            if skills:
                pills_html = " ".join([
                    f"<span style='background:#2d3154;color:#a5b4fc;padding:4px 12px;border-radius:20px;font-size:13px;margin:3px;display:inline-block'>{s}</span>"
                    for s in skills
                ])
                st.markdown(pills_html, unsafe_allow_html=True)
            else:
                st.caption("No skills found")

            st.markdown("#### 🟢 Strengths")
            for s in resume.get("strengths", []):
                st.markdown(f"✓ {s}")

            st.markdown("#### 🔴 Areas to Improve")
            for w in resume.get("weak_areas", []):
                st.markdown(f"• {w}")

        with col2:
            st.markdown("#### 📁 Projects")
            for proj in resume.get("projects", []):
                with st.expander(proj.get("name", "Project")):
                    st.write(proj.get("description", ""))
                    tech = proj.get("tech_stack", [])
                    if tech:
                        st.caption("Tech: " + ", ".join(tech))

            st.markdown("#### 🎓 Education")
            for edu in resume.get("education", []):
                st.markdown(f"**{edu.get('degree', '')}** — {edu.get('institution', '')}")
                if edu.get("gpa"):
                    st.caption(f"GPA: {edu.get('gpa')} | {edu.get('year', '')}")

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### ✅ Required Skills")
            for skill in jd.get("required_skills", []):
                st.markdown(f"• {skill}")

            st.markdown("#### ⭐ Nice to Have")
            for skill in jd.get("nice_to_have_skills", []):
                st.markdown(f"• {skill}")

        with col2:
            st.markdown("#### 📌 Key Technologies")
            for tech in jd.get("key_technologies", []):
                st.markdown(f"• {tech}")

            st.markdown("#### 📋 Responsibilities")
            for resp in jd.get("responsibilities", []):
                st.markdown(f"• {resp}")

    with tab3:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("#### ✅ Strong Matches")
            for m in gap.get("strong_matches", []):
                st.markdown(f'<span class="score-badge score-good">✓ {m}</span>', unsafe_allow_html=True)
                st.markdown("")

        with col2:
            st.markdown("#### ❌ Missing Skills")
            for m in gap.get("missing_skills", []):
                st.markdown(f'<span class="score-badge score-poor">✗ {m}</span>', unsafe_allow_html=True)
                st.markdown("")

        with col3:
            st.markdown("#### 🟡 Partial Matches")
            for m in gap.get("partial_matches", []):
                st.markdown(f'<span class="score-badge score-ok">~ {m}</span>', unsafe_allow_html=True)
                st.markdown("")

        st.markdown("#### 💡 Recommendations")
        for i, rec in enumerate(gap.get("recommendations", []), 1):
            st.info(f"{i}. {rec}")

        st.markdown("#### 🎯 Interview Focus Areas")
        focus = gap.get("interview_focus_areas", [])
        if focus:
            st.warning("Expect heavy questioning on: " + ", ".join(focus))

    with tab4:
        questions = st.session_state.questions
        st.markdown(f"**{len(questions)} questions generated across all categories**")

        category_icons = {
            "easy": "🟢", "medium": "🟡", "hard": "🔴",
            "coding": "💻", "behavioral": "🤝", "project_based": "📁"
        }

        cats = {}
        for q in questions:
            cat = q.get("category", "other")
            cats.setdefault(cat, []).append(q)

        for cat, qs in cats.items():
            with st.expander(f"{category_icons.get(cat, '•')} {cat.replace('_', ' ').title()} ({len(qs)} questions)"):
                for i, q in enumerate(qs, 1):
                    st.markdown(f"**{i}.** {q['question']}")
                    if q.get("hint"):
                        st.caption(f"💡 Hint: {q['hint']}")
                    st.divider()

        st.markdown("---")
        if st.button("🎤 Start Mock Interview", type="primary", use_container_width=True):
            st.session_state.page = "interview"
            st.session_state.current_q_index = 0
            st.session_state.answers = {}
            st.rerun()


# ─── Page: Mock Interview ─────────────────────────────────────────────────────

def page_interview():
    st.markdown("# 🎤 Mock Interview")

    questions = st.session_state.questions
    if not questions:
        st.warning("No questions found. Please go back and upload your documents first.")
        return

    total = len(questions)
    current_idx = st.session_state.current_q_index
    answered = len(st.session_state.answers)

    # Interview complete
    if st.session_state.interview_done or current_idx >= total:
        st.success("🎉 Interview Complete!")
        st.balloons()
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📈 View Performance Report", type="primary", use_container_width=True):
                with st.spinner("Generating performance report..."):
                    perf = api_get(f"/api/performance-report/{st.session_state.session_id}")
                    if perf:
                        st.session_state.performance = perf
                        st.session_state.page = "performance"
                        st.rerun()
        with col2:
            if st.button("📚 Generate Study Plan", use_container_width=True):
                st.session_state.page = "study_plan"
                st.rerun()
        return

    # Progress
    st.markdown(f'<div class="progress-label">Question {current_idx + 1} of {total}</div>', unsafe_allow_html=True)
    st.progress((current_idx) / total)

    # Sidebar mini-tracker
    with st.sidebar:
        st.markdown("#### 📋 Question Progress")
        cat_counts = {}
        for q in questions:
            c = q.get("category", "other")
            cat_counts[c] = cat_counts.get(c, 0) + 1

        icons = {"easy":"🟢","medium":"🟡","hard":"🔴","coding":"💻","behavioral":"🤝","project_based":"📁"}
        for c, cnt in cat_counts.items():
            answered_in_cat = sum(
                1 for i, q in enumerate(questions)
                if q.get("category") == c and i in st.session_state.answers
            )
            st.caption(f"{icons.get(c,'•')} {c.replace('_',' ').title()}: {answered_in_cat}/{cnt}")

    # Current question
    q = questions[current_idx]
    category = q.get("category", "")
    question_text = q.get("question", "")
    hint = q.get("hint", "")

    st.markdown(f"""
    <div class="question-card">
        <div class="category-pill">{category_label(category)}</div>
        <div style='font-size:20px;font-weight:600;color:#e2e8f0;line-height:1.5'>{question_text}</div>
    </div>
    """, unsafe_allow_html=True)

    # Answer input
    answer_key = f"answer_{current_idx}"
    answer = st.text_area(
        "✍️ Your Answer",
        key=answer_key,
        height=180,
        placeholder="Type your answer here. Take your time, think out loud...",
    )

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        if st.button("✅ Submit Answer & Continue", type="primary", use_container_width=True):
            if not answer.strip():
                st.warning("Please write an answer before submitting.")
            else:
                with st.spinner("🤖 Evaluating your answer..."):
                    eval_result = api_post(
                        "/api/evaluate-answer",
                        json={
                            "session_id": st.session_state.session_id,
                            "question": question_text,
                            "answer": answer,
                            "hint": hint,
                        },
                    )
                    if eval_result:
                        st.session_state.answers[current_idx] = {
                            "question": question_text,
                            "category": category,
                            "answer": answer,
                            "evaluation": eval_result,
                        }
                        # Show quick feedback
                        overall = eval_result.get("overall_score", 0)
                        verdict = eval_result.get("verdict", "")
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.metric("Overall Score", f"{overall}/10")
                        with col_b:
                            st.metric("Verdict", f"{verdict_emoji(verdict)} {verdict}")

                        with st.expander("💬 Quick Feedback", expanded=True):
                            strengths = eval_result.get("strengths", [])
                            improvements = eval_result.get("improvements", [])
                            if strengths:
                                st.success("**Strengths:** " + " | ".join(strengths))
                            if improvements:
                                st.warning("**Improve:** " + " | ".join(improvements))

                        time.sleep(0.5)
                        st.session_state.current_q_index += 1

                        if st.session_state.current_q_index >= total:
                            st.session_state.interview_done = True

                        st.rerun()

    with col2:
        if st.button("⏭️ Skip Question", use_container_width=True):
            st.session_state.current_q_index += 1
            if st.session_state.current_q_index >= total:
                st.session_state.interview_done = True
            st.rerun()

    with col3:
        show_hint = st.checkbox("💡 Show Hint", key=f"hint_{current_idx}")

    if show_hint and hint:
        st.info(f"**Hint:** {hint}")

    # Previously answered questions
    if st.session_state.answers:
        st.markdown("---")
        with st.expander(f"📝 View Previous Answers ({answered} answered)", expanded=False):
            for idx, data in sorted(st.session_state.answers.items(), reverse=True):
                ev = data.get("evaluation", {})
                q_text = data.get("question", "")
                score = ev.get("overall_score", 0)
                verdict = ev.get("verdict", "")
                st.markdown(f"""
                <div class="feedback-card">
                    <div style='font-size:13px;color:#94a3b8'>Q{idx+1} · {category_label(data.get('category',''))}</div>
                    <div style='font-weight:600;margin:6px 0'>{q_text}</div>
                    <div>Score: <b>{score}/10</b> &nbsp; {verdict_emoji(verdict)} {verdict}</div>
                </div>
                """, unsafe_allow_html=True)


# ─── Page: Performance ───────────────────────────────────────────────────────

def page_performance():
    st.markdown("# 📈 Performance Report")

    perf = st.session_state.performance
    if not perf:
        with st.spinner("Fetching performance data..."):
            perf = api_get(f"/api/performance-report/{st.session_state.session_id}")
            if perf:
                st.session_state.performance = perf

    if not perf:
        st.warning("No performance data yet. Complete the mock interview first.")
        return

    scores = perf.get("average_scores", {})
    verdict_breakdown = perf.get("verdict_breakdown", {})

    # Score metrics
    st.markdown("### 📊 Average Scores")
    cols = st.columns(5)
    metric_data = [
        ("🎯 Overall", scores.get("overall", 0)),
        ("🧠 Technical", scores.get("technical_accuracy", 0)),
        ("💬 Communication", scores.get("communication", 0)),
        ("💪 Confidence", scores.get("confidence", 0)),
        ("✅ Completeness", scores.get("completeness", 0)),
    ]
    for col, (label, val) in zip(cols, metric_data):
        col.metric(label, f"{val}/10")

    # Verdict breakdown
    st.markdown("### 🏆 Verdict Breakdown")
    v_col1, v_col2, v_col3 = st.columns(3)
    v_col1.metric("✅ Good", verdict_breakdown.get("Good", 0))
    v_col2.metric("⚠️ Needs Improvement", verdict_breakdown.get("Needs Improvement", 0))
    v_col3.metric("❌ Poor", verdict_breakdown.get("Poor", 0))

    # Top Strengths & Improvements
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 💪 Top Strengths")
        for s in perf.get("top_strengths", []):
            st.success(f"✓ {s}")

    with col2:
        st.markdown("### 🔧 Top Improvement Areas")
        for imp in perf.get("top_improvements", []):
            st.warning(f"• {imp}")

    # Per-question breakdown
    st.markdown("### 📋 Question-by-Question Breakdown")
    evaluations = perf.get("evaluations", [])
    for i, ev in enumerate(evaluations, 1):
        overall = ev.get("overall_score", 0)
        verdict = ev.get("verdict", "")
        sc = score_color_class(overall)

        with st.expander(
            f"Q{i}: {ev.get('question', '')[:70]}... — {verdict_emoji(verdict)} {verdict} ({overall}/10)"
        ):
            col_a, col_b, col_c, col_d = st.columns(4)
            col_a.metric("Confidence", f"{ev.get('confidence_score',0)}/10")
            col_b.metric("Technical", f"{ev.get('technical_accuracy',0)}/10")
            col_c.metric("Communication", f"{ev.get('communication_clarity',0)}/10")
            col_d.metric("Completeness", f"{ev.get('completeness',0)}/10")

            st.markdown("**Your Answer:**")
            st.write(ev.get("answer", ""))

            col_x, col_y = st.columns(2)
            with col_x:
                st.markdown("**✅ Strengths:**")
                for s in ev.get("strengths", []):
                    st.markdown(f"• {s}")
            with col_y:
                st.markdown("**🔧 Improvements:**")
                for imp in ev.get("improvements", []):
                    st.markdown(f"• {imp}")

            if ev.get("model_answer_snippet"):
                st.info(f"**What a great answer covers:** {ev.get('model_answer_snippet')}")

    st.markdown("---")
    if st.button("📚 Generate Personalized Study Plan", type="primary", use_container_width=True):
        st.session_state.page = "study_plan"
        st.rerun()


# ─── Page: Study Plan ─────────────────────────────────────────────────────────

def page_study_plan():
    st.markdown("# 📚 Personalized Study Plan")

    plan = st.session_state.study_plan
    if not plan:
        with st.spinner("🤖 Study Planner Agent is creating your roadmap... (~30 seconds)"):
            plan = api_post("/api/study-plan", json={"session_id": st.session_state.session_id})
            if plan:
                st.session_state.study_plan = plan

    if not plan:
        st.warning("Could not generate study plan. Try completing the interview first.")
        return

    # Overview
    st.markdown(f"""
    <div style='background:#1e2130;border-left:4px solid #6366f1;border-radius:8px;padding:16px 20px;margin-bottom:24px'>
        <div style='font-size:16px;color:#e2e8f0'>{plan.get("overview", "")}</div>
    </div>
    """, unsafe_allow_html=True)

    # Quick wins
    quick_wins = plan.get("quick_wins", [])
    if quick_wins:
        st.markdown("### ⚡ Quick Wins — Do This Week")
        for qw in quick_wins:
            st.success(f"→ {qw}")

    # 4-week plan
    st.markdown("### 🗓️ 4-Week Roadmap")
    weeks = plan.get("weeks", [])
    for week_data in weeks:
        week_num = week_data.get("week", "")
        theme = week_data.get("theme", "")
        topics = week_data.get("topics", [])

        with st.expander(f"📅 Week {week_num}: {theme}", expanded=(week_num == 1)):
            for topic in topics:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**{topic.get('topic', '')}**")
                    st.caption(f"Why: {topic.get('why', '')}")
                    resources = topic.get("resources", [])
                    if resources:
                        st.caption("Resources: " + " | ".join(resources))
                with col2:
                    hours = topic.get("estimated_hours", 0)
                    st.metric("Hours", f"{hours}h")
                st.divider()

    # Daily habits & mock schedule
    col1, col2 = st.columns(2)
    with col1:
        daily = plan.get("daily_practice", [])
        if daily:
            st.markdown("### 🌅 Daily Habits")
            for habit in daily:
                st.markdown(f"• {habit}")

    with col2:
        mock_schedule = plan.get("mock_interview_schedule", "")
        if mock_schedule:
            st.markdown("### 🎤 Mock Interview Schedule")
            st.info(mock_schedule)

    # Restart button
    st.markdown("---")
    if st.button("🔄 Start a New Session", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.session_state.page = "home"
        st.rerun()


# ─── Router ───────────────────────────────────────────────────────────────────

render_sidebar()

page_map = {
    "home": page_home,
    "analysis": page_analysis,
    "interview": page_interview,
    "performance": page_performance,
    "study_plan": page_study_plan,
}

page_fn = page_map.get(st.session_state.page, page_home)
page_fn()
