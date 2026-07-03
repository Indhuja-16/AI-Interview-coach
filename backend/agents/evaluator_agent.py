"""
Evaluation Agent
Scores each answer and gives structured feedback.
Also generates a cumulative performance report.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from backend.models.llm_client import get_llm
from backend.prompts.prompts import EVALUATION_PROMPT


class EvaluationAgent:
    def __init__(self):
        self.llm = get_llm()
        self.evaluations = []

    def evaluate_answer(self, question: str, answer: str, hint: str, job_title: str) -> dict:
        """
        Score a single answer on multiple dimensions.
        Returns confidence, technical_accuracy, communication, completeness scores.
        """
        prompt = EVALUATION_PROMPT.format(
            question=question,
            hint=hint,
            answer=answer,
            job_title=job_title,
        )
        result = self.llm.chat_json(
            prompt,
            system="You are an expert interview coach. Be fair, specific, and constructive. Always return valid JSON.",
        )
        result["question"] = question
        result["answer"] = answer
        self.evaluations.append(result)
        return result

    def get_performance_summary(self) -> dict:
        """
        Aggregate all evaluations into an overall performance summary.
        """
        if not self.evaluations:
            return {"error": "No evaluations yet"}

        total = len(self.evaluations)
        avg_scores = {
            "confidence": round(sum(e.get("confidence_score", 0) for e in self.evaluations) / total, 1),
            "technical_accuracy": round(sum(e.get("technical_accuracy", 0) for e in self.evaluations) / total, 1),
            "communication": round(sum(e.get("communication_clarity", 0) for e in self.evaluations) / total, 1),
            "completeness": round(sum(e.get("completeness", 0) for e in self.evaluations) / total, 1),
            "overall": round(sum(e.get("overall_score", 0) for e in self.evaluations) / total, 1),
        }

        verdicts = [e.get("verdict", "") for e in self.evaluations]
        good_count = verdicts.count("Good")
        improvement_count = verdicts.count("Needs Improvement")
        poor_count = verdicts.count("Poor")

        all_improvements = []
        all_strengths = []
        for e in self.evaluations:
            all_improvements.extend(e.get("improvements", []))
            all_strengths.extend(e.get("strengths", []))

        return {
            "total_questions": total,
            "average_scores": avg_scores,
            "verdict_breakdown": {
                "Good": good_count,
                "Needs Improvement": improvement_count,
                "Poor": poor_count,
            },
            "top_strengths": list(set(all_strengths))[:5],
            "top_improvements": list(set(all_improvements))[:5],
            "evaluations": self.evaluations,
        }

    def summary_text(self) -> str:
        """Plain text summary for use in study planner prompt."""
        summary = self.get_performance_summary()
        scores = summary.get("average_scores", {})
        improvements = ", ".join(summary.get("top_improvements", []))
        return (
            f"Overall Score: {scores.get('overall', 0)}/10\n"
            f"Technical Accuracy: {scores.get('technical_accuracy', 0)}/10\n"
            f"Communication: {scores.get('communication', 0)}/10\n"
            f"Key Improvement Areas: {improvements}"
        )
