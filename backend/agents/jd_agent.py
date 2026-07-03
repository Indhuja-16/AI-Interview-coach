"""
Job Description Analysis Agent
Extracts requirements, skills, and responsibilities from a JD.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
    
from backend.models.llm_client import get_llm
from backend.prompts.prompts import JD_ANALYSIS_PROMPT


class JDAgent:
    def __init__(self):
        self.llm = get_llm()

    def analyze(self, jd_text: str) -> dict:
        """
        Parse job description into structured requirements.
        Returns required skills, responsibilities, etc.
        """
        prompt = JD_ANALYSIS_PROMPT.format(jd_text=jd_text)
        result = self.llm.chat_json(
            prompt,
            system="You are an expert technical recruiter. Always return valid JSON.",
        )
        return result

    def summarize(self, jd_data: dict) -> str:
        """Create a plain-text summary for use in other prompts."""
        title = jd_data.get("job_title", "Software Engineer")
        company = jd_data.get("company", "the company")
        required = ", ".join(jd_data.get("required_skills", []))
        nice = ", ".join(jd_data.get("nice_to_have_skills", []))
        tech = ", ".join(jd_data.get("key_technologies", []))
        exp = jd_data.get("experience_required", "Not specified")

        return (
            f"Role: {title} at {company}\n"
            f"Experience Required: {exp}\n"
            f"Required Skills: {required}\n"
            f"Nice to Have: {nice}\n"
            f"Key Technologies: {tech}"
        )
