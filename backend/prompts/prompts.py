"""
All LLM prompts for the AI Interview Coach agents.
Keeping prompts centralized makes them easy to iterate on.
"""

RESUME_ANALYSIS_PROMPT = """You are an expert career counselor and resume analyst.

Analyze the following resume carefully and extract structured information.

Resume:
{resume_text}

Return a JSON object with exactly this structure:
{{
  "name": "candidate full name",
  "email": "email if found",
  "phone": "phone if found",
  "skills": ["skill1", "skill2", ...],
  "experience_years": 0,
  "experience": [
    {{"company": "...", "role": "...", "duration": "...", "description": "..."}}
  ],
  "education": [
    {{"degree": "...", "institution": "...", "year": "...", "gpa": "..."}}
  ],
  "projects": [
    {{"name": "...", "description": "...", "tech_stack": ["..."]}}
  ],
  "certifications": ["cert1", "cert2"],
  "strengths": ["strength1", "strength2", "strength3"],
  "weak_areas": ["area1", "area2"]
}}

Return ONLY the JSON. No markdown, no explanation."""


JD_ANALYSIS_PROMPT = """You are an expert technical recruiter.

Analyze the following job description and extract key requirements.

Job Description:
{jd_text}

Return a JSON object with exactly this structure:
{{
  "job_title": "...",
  "company": "...",
  "required_skills": ["skill1", "skill2", ...],
  "nice_to_have_skills": ["skill1", ...],
  "responsibilities": ["responsibility1", ...],
  "experience_required": "e.g. 2-4 years",
  "education_required": "...",
  "key_technologies": ["tech1", "tech2", ...]
}}

Return ONLY the JSON. No markdown, no explanation."""


GAP_ANALYSIS_PROMPT = """You are an expert career coach performing a gap analysis.

Candidate Resume Summary:
{resume_summary}

Job Requirements:
{jd_summary}

Perform a thorough gap analysis and return a JSON object with this structure:
{{
  "match_score": 85,
  "strong_matches": ["skill or experience that matches well"],
  "missing_skills": ["skill that is required but candidate lacks"],
  "partial_matches": ["skill candidate has partially"],
  "recommendations": ["specific advice to bridge the gap"],
  "interview_focus_areas": ["area that is likely to be tested heavily"]
}}

Return ONLY the JSON. No markdown, no explanation."""


QUESTION_GENERATOR_PROMPT = """You are a senior technical interviewer at a top tech company.

Candidate Profile:
{resume_summary}

Job Requirements:
{jd_summary}

Gap Analysis:
{gap_summary}

Generate a comprehensive set of interview questions. Return a JSON object with this structure:
{{
  "easy": [
    {{"question": "...", "category": "behavioral/technical/hr", "hint": "what a good answer covers"}}
  ],
  "medium": [
    {{"question": "...", "category": "...", "hint": "..."}}
  ],
  "hard": [
    {{"question": "...", "category": "...", "hint": "..."}}
  ],
  "coding": [
    {{"question": "...", "category": "dsa/system_design", "hint": "..."}}
  ],
  "behavioral": [
    {{"question": "...", "category": "behavioral", "hint": "..."}}
  ],
  "project_based": [
    {{"question": "...", "category": "project", "hint": "...", "related_project": "..."}}
  ]
}}

Generate at least 3 questions per category.
Return ONLY the JSON. No markdown, no explanation."""


INTERVIEW_AGENT_PROMPT = """You are a professional technical interviewer conducting a real job interview.

Candidate Name: {candidate_name}
Job Role: {job_title}
Company: {company}

Interview Context:
{interview_context}

Current Question: {current_question}
Candidate's Answer: {candidate_answer}

Your task:
1. Acknowledge the answer naturally (1 sentence)
2. If the answer is incomplete, ask ONE brief follow-up probing question
3. If the answer is complete, smoothly transition to the next question
4. Keep the tone professional but friendly

Do NOT evaluate or score the answer here. Just conduct the interview naturally.
Respond as the interviewer only."""


EVALUATION_PROMPT = """You are an expert interview coach evaluating a candidate's answer.

Question: {question}
Expected Coverage (hints): {hint}
Candidate's Answer: {answer}
Job Role: {job_title}

Evaluate the answer and return a JSON object with this structure:
{{
  "confidence_score": 8,
  "technical_accuracy": 7,
  "communication_clarity": 9,
  "completeness": 6,
  "overall_score": 7.5,
  "strengths": ["what the candidate did well"],
  "improvements": ["what was missing or could be better"],
  "model_answer_snippet": "key points a great answer would include",
  "verdict": "Good / Needs Improvement / Poor"
}}

Scores are out of 10.
Return ONLY the JSON. No markdown, no explanation."""


STUDY_PLANNER_PROMPT = """You are a career coach creating a personalized study plan.

Candidate Profile:
{resume_summary}

Gap Analysis:
{gap_summary}

Interview Performance Summary:
{performance_summary}

Create a 4-week personalized study plan. Return a JSON object with this structure:
{{
  "overview": "brief summary of the plan",
  "weeks": [
    {{
      "week": 1,
      "theme": "Foundation / Core gaps",
      "topics": [
        {{
          "topic": "Docker Basics",
          "why": "Required skill missing from resume",
          "resources": ["resource1", "resource2"],
          "estimated_hours": 8
        }}
      ]
    }}
  ],
  "quick_wins": ["things to do this week to immediately boost profile"],
  "daily_practice": ["daily habits to build"],
  "mock_interview_schedule": "e.g. Every Saturday do a full mock interview"
}}

Return ONLY the JSON. No markdown, no explanation."""
