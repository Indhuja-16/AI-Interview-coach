"""
Gap Analysis Agent
Compares resume against job description to find skill gaps.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
    
from backend.models.llm_client import get_llm
from backend.prompts.prompts import GAP_ANALYSIS_PROMPT


class GapAnalysisAgent:
    def __init__(self):
        self.llm = get_llm()

    def analyze(self, resume_summary: str, jd_summary: str) -> dict:
        """
        Compare resume vs job description.
        Returns match score, missing skills, and recommendations.
        """
        prompt = GAP_ANALYSIS_PROMPT.format(
            resume_summary=resume_summary,
            jd_summary=jd_summary,
        )
        result = self.llm.chat_json(
            prompt,
            system="You are an expert career coach. Always return valid JSON.",
        )
        return result

    def summarize(self, gap_data: dict) -> str:
        """Create a plain-text summary for use in other prompts."""
        score = gap_data.get("match_score", 0)
        missing = ", ".join(gap_data.get("missing_skills", []))
        strong = ", ".join(gap_data.get("strong_matches", []))
        focus = ", ".join(gap_data.get("interview_focus_areas", []))

        return (
            f"Match Score: {score}%\n"
            f"Strong Matches: {strong}\n"
            f"Missing Skills: {missing}\n"
            f"Interview Focus Areas: {focus}"
        )
