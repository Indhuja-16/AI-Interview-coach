"""
AI Interview Coach - FastAPI Backend
All API endpoints for the interview coaching system.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import uuid
import json
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from backend.utils.document_parser import extract_text
from backend.agents.resume_agent import ResumeAgent
from backend.agents.jd_agent import JDAgent
from backend.agents.gap_agent import GapAnalysisAgent
from backend.agents.question_agent import QuestionGeneratorAgent
from backend.agents.evaluator_agent import EvaluationAgent
from backend.agents.planner_agent import StudyPlannerAgent
from backend.rag.vectorstore import VectorStore

app = FastAPI(
    title="AI Interview Coach",
    description="Multi-agent AI system for mock interview preparation",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store (use Redis in production)
sessions: dict = {}


# ─── Pydantic Models ────────────────────────────────────────────────────────

class EvaluateAnswerRequest(BaseModel):
    session_id: str
    question: str
    answer: str
    hint: str = ""


class StudyPlanRequest(BaseModel):
    session_id: str


class InterviewResponseRequest(BaseModel):
    session_id: str
    question_index: int
    answer: str


# ─── Health Check ────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "AI Interview Coach is running 🎯"}


@app.get("/health")
def health():
    return {"status": "ok"}


# ─── Phase 1: Upload & Analyze ───────────────────────────────────────────────

@app.post("/api/upload-and-analyze")
async def upload_and_analyze(
    resume: UploadFile = File(...),
    job_description: UploadFile = File(...),
    company_name: str = Form(default=""),
):
    """
    Upload resume and job description.
    Runs: Resume Analysis → JD Analysis → Gap Analysis → Question Generation
    Returns everything needed to start the interview.
    """
    session_id = str(uuid.uuid4())

    try:
        # 1. Extract text from uploaded files
        resume_bytes = await resume.read()
        jd_bytes = await job_description.read()

        resume_text = extract_text(resume_bytes, resume.filename)
        jd_text = extract_text(jd_bytes, job_description.filename)

        if not resume_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from resume.")
        if not jd_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from job description.")

        # 2. Store in vector DB for RAG
        vs = VectorStore(session_id)
        vs.add_document(resume_text, doc_type="resume")
        vs.add_document(jd_text, doc_type="job_description")

        # 3. Run agents
        resume_agent = ResumeAgent()
        resume_data = resume_agent.analyze(resume_text)
        resume_summary = resume_agent.summarize(resume_data)

        jd_agent = JDAgent()
        jd_data = jd_agent.analyze(jd_text)
        # Override company name if provided
        if company_name:
            jd_data["company"] = company_name
        jd_summary = jd_agent.summarize(jd_data)

        gap_agent = GapAnalysisAgent()
        gap_data = gap_agent.analyze(resume_summary, jd_summary)
        gap_summary = gap_agent.summarize(gap_data)

        question_agent = QuestionGeneratorAgent()
        questions_data = question_agent.generate(resume_summary, jd_summary, gap_summary)
        flat_questions = question_agent.flatten(questions_data)

        # 4. Save session
        sessions[session_id] = {
            "resume_data": resume_data,
            "resume_summary": resume_summary,
            "jd_data": jd_data,
            "jd_summary": jd_summary,
            "gap_data": gap_data,
            "gap_summary": gap_summary,
            "questions": flat_questions,
            "questions_categorized": questions_data,
            "evaluations": [],
            "current_question_index": 0,
        }

        return {
            "session_id": session_id,
            "resume_data": resume_data,
            "jd_data": jd_data,
            "gap_data": gap_data,
            "questions": flat_questions,
            "questions_categorized": questions_data,
            "total_questions": len(flat_questions),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ─── Phase 2: Evaluate a Single Answer ──────────────────────────────────────

@app.post("/api/evaluate-answer")
async def evaluate_answer(req: EvaluateAnswerRequest):
    """
    Evaluate a single interview answer.
    Returns scores and feedback.
    """
    if req.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found.")

    session = sessions[req.session_id]
    job_title = session["jd_data"].get("job_title", "Software Engineer")

    evaluator = EvaluationAgent()
    # Restore previous evaluations
    evaluator.evaluations = session.get("evaluations", [])

    eval_result = evaluator.evaluate_answer(
        question=req.question,
        answer=req.answer,
        hint=req.hint,
        job_title=job_title,
    )

    # Save updated evaluations
    session["evaluations"] = evaluator.evaluations

    return eval_result


# ─── Phase 2: Get Full Performance Report ───────────────────────────────────

@app.get("/api/performance-report/{session_id}")
async def get_performance_report(session_id: str):
    """Return aggregated performance across all answered questions."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found.")

    session = sessions[session_id]
    evaluator = EvaluationAgent()
    evaluator.evaluations = session.get("evaluations", [])
    return evaluator.get_performance_summary()


# ─── Phase 3: Generate Study Plan ───────────────────────────────────────────

@app.post("/api/study-plan")
async def generate_study_plan(req: StudyPlanRequest):
    """
    Generate a personalized 4-week study plan.
    Requires at least some evaluations to be done.
    """
    if req.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found.")

    session = sessions[req.session_id]

    evaluator = EvaluationAgent()
    evaluator.evaluations = session.get("evaluations", [])
    perf_summary = evaluator.summary_text() if evaluator.evaluations else "No interview conducted yet."

    planner = StudyPlannerAgent()
    plan = planner.create_plan(
        resume_summary=session["resume_summary"],
        gap_summary=session["gap_summary"],
        performance_summary=perf_summary,
    )

    return plan


# ─── Utility: Get Session ───────────────────────────────────────────────────

@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    """Return session data (questions, resume data, etc.)."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found.")
    session = sessions[session_id]
    return {
        "resume_data": session["resume_data"],
        "jd_data": session["jd_data"],
        "gap_data": session["gap_data"],
        "questions": session["questions"],
        "total_questions": len(session["questions"]),
    }
