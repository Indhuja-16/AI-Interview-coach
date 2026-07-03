"""
Interview Agent
Conducts a conversational mock interview session.
Maintains conversation history and flows between questions.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
    
from backend.models.llm_client import get_llm
from backend.prompts.prompts import INTERVIEW_AGENT_PROMPT


class InterviewAgent:
    def __init__(self, candidate_name: str, job_title: str, company: str):
        self.llm = get_llm()
        self.candidate_name = candidate_name
        self.job_title = job_title
        self.company = company
        self.conversation_history = []

    def start_interview(self, first_question: str) -> str:
        """Generate the opening message and ask the first question."""
        opening = (
            f"Hello {self.candidate_name}! Welcome to your mock interview for the "
            f"**{self.job_title}** position at **{self.company}**.\n\n"
            f"I'll be your interviewer today. Feel free to take a moment to think before answering. "
            f"Let's begin!\n\n"
            f"**Question:** {first_question}"
        )
        self.conversation_history.append({
            "role": "assistant",
            "content": opening
        })
        return opening

    def respond(self, candidate_answer: str, current_question: str, next_question: str = None) -> str:
        """
        Process candidate's answer and generate the interviewer's next response.
        If next_question is provided, transition to it after acknowledging the answer.
        """
        # Add candidate answer to history
        self.conversation_history.append({
            "role": "user",
            "content": candidate_answer
        })

        interview_context = f"Previous conversation has {len(self.conversation_history)} turns."
        if next_question:
            interview_context += f"\nNext question to ask: {next_question}"

        prompt = INTERVIEW_AGENT_PROMPT.format(
            candidate_name=self.candidate_name,
            job_title=self.job_title,
            company=self.company,
            interview_context=interview_context,
            current_question=current_question,
            candidate_answer=candidate_answer,
        )

        # Build messages for the LLM
        messages = [
            {
                "role": "system",
                "content": (
                    f"You are a professional interviewer conducting an interview for {self.job_title} at {self.company}. "
                    "Be professional, warm, and concise. Ask one question at a time."
                )
            },
            *self.conversation_history[-6:],  # keep recent context
            {"role": "user", "content": prompt}
        ]

        response = ""
        for chunk in self.llm.chat_stream(messages):
            response += chunk

        # If we have a next question and the response doesn't include it, append it
        if next_question and next_question not in response:
            response += f"\n\n**Next Question:** {next_question}"

        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })

        return response

    def wrap_up(self) -> str:
        """Generate a closing message at the end of the interview."""
        closing = (
            f"That concludes our mock interview, {self.candidate_name}! "
            f"Thank you for your time and thoughtful answers. "
            f"I'll now provide you with detailed feedback and a personalized study plan. "
            f"Best of luck with your preparation! 🎯"
        )
        return closing
