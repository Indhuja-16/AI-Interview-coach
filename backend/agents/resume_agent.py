"""
Resume Analysis Agent
Extracts structured information from a resume.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
    
from backend.models.llm_client import get_llm
from backend.prompts.prompts import RESUME_ANALYSIS_PROMPT


class ResumeAgent:
    def __init__(self):
        self.llm = get_llm()

    def analyze(self, resume_text: str) -> dict:
        """
        Parse resume text into structured profile.
        Returns a dict with skills, experience, projects, etc.
        """
        prompt = RESUME_ANALYSIS_PROMPT.format(resume_text=resume_text)
        result = self.llm.chat_json(
            prompt,
            system="You are an expert resume analyst. Always return valid JSON.",
        )
        return result

    def summarize(self, resume_data: dict) -> str:
        """Create a plain-text summary for use in other prompts."""
        name = resume_data.get("name", "Candidate")
        skills = ", ".join(resume_data.get("skills", []))
        exp_years = resume_data.get("experience_years", 0)
        projects = ", ".join([p.get("name", "") for p in resume_data.get("projects", [])])
        strengths = ", ".join(resume_data.get("strengths", []))
        weak_areas = ", ".join(resume_data.get("weak_areas", []))

        return (
            f"Name: {name}\n"
            f"Experience: {exp_years} years\n"
            f"Skills: {skills}\n"
            f"Projects: {projects}\n"
            f"Strengths: {strengths}\n"
            f"Areas to Improve: {weak_areas}"
        )
