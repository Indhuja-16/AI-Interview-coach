"""
Question Generator Agent
Creates personalized interview questions based on resume + JD + gap analysis.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from backend.models.llm_client import get_llm
from backend.prompts.prompts import QUESTION_GENERATOR_PROMPT


class QuestionGeneratorAgent:
    def __init__(self):
        self.llm = get_llm()

    def generate(self, resume_summary: str, jd_summary: str, gap_summary: str) -> dict:
        """
        Generate a comprehensive, categorized set of interview questions.
        Categories: easy, medium, hard, coding, behavioral, project_based
        """
        prompt = QUESTION_GENERATOR_PROMPT.format(
            resume_summary=resume_summary,
            jd_summary=jd_summary,
            gap_summary=gap_summary,
        )
        result = self.llm.chat_json(
            prompt,
            system="You are a senior technical interviewer. Always return valid JSON.",
            temperature=0.5,  # slightly higher for question variety
        )
        return result

    def flatten(self, questions: dict) -> list:
        """
        Flatten all question categories into a single ordered list
        for use during the mock interview.
        Order: easy → behavioral → project_based → medium → hard → coding
        """
        order = ["easy", "behavioral", "project_based", "medium", "hard", "coding"]
        flat = []
        for category in order:
            for q in questions.get(category, []):
                flat.append({
                    "category": category,
                    "question": q.get("question", ""),
                    "hint": q.get("hint", ""),
                })
        return flat
