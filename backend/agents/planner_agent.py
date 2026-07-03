"""
Study Planner Agent
Creates a personalized 4-week study roadmap based on gaps and performance.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from backend.models.llm_client import get_llm
from backend.prompts.prompts import STUDY_PLANNER_PROMPT


class StudyPlannerAgent:
    def __init__(self):
        self.llm = get_llm()

    def create_plan(self, resume_summary: str, gap_summary: str, performance_summary: str) -> dict:
        """
        Generate a personalized 4-week study plan.
        """
        prompt = STUDY_PLANNER_PROMPT.format(
            resume_summary=resume_summary,
            gap_summary=gap_summary,
            performance_summary=performance_summary,
        )
        result = self.llm.chat_json(
            prompt,
            system="You are an expert career coach. Create practical, specific study plans. Always return valid JSON.",
            temperature=0.4,
        )
        return result
