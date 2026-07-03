# 🎯 AI Interview Coach

A multi-agent AI system that helps you prepare for job interviews — personalized to your resume and the specific job you're applying for.

---

## What It Does

Upload your **resume** and a **job description**, and the system:

1. **Analyzes** your resume (skills, projects, experience)
2. **Parses** the job description (required skills, responsibilities)
3. **Computes a gap analysis** (match score, missing skills, recommendations)
4. **Generates tailored interview questions** across 6 categories
5. **Conducts a mock interview** with real-time AI evaluation
6. **Gives detailed feedback** per answer (confidence, accuracy, communication)
7. **Creates a personalized 4-week study plan** to close skill gaps

---

## Architecture

```
User
 │
 ▼
Streamlit Frontend (port 8501)
 │
 ▼
FastAPI Backend (port 8000)
 │
 ├── Resume Analysis Agent
 ├── JD Analysis Agent
 ├── Gap Analysis Agent
 ├── Question Generator Agent
 ├── Evaluation Agent
 ├── Study Planner Agent
 │
 └── ChromaDB (RAG vector store)
        └── sentence-transformers (embeddings)
```

All agents are powered by **Groq** (free, fast LLM API).

---

## Setup

### 1. Clone / Download

```bash
cd AI-Interview-Coach
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up API Key

```bash
cp .env.example .env
```

Edit `.env` and add your **Groq API key**:
```
GROQ_API_KEY=your_key_here
```

Get a free key at: https://console.groq.com

### 5. Run the Application

**Option A — Single command (recommended):**
```bash
python run.py
```

**Option B — Run separately:**
```bash
# Terminal 1
uvicorn backend.main:app --reload --port 8000

# Terminal 2
streamlit run frontend/app.py
```

Then open **http://localhost:8501** in your browser.

---

## Folder Structure

```
AI-Interview-Coach/
│
├── backend/
│   ├── agents/
│   │   ├── resume_agent.py       # Extracts skills, projects from resume
│   │   ├── jd_agent.py           # Parses job description
│   │   ├── gap_agent.py          # Computes resume vs JD gap
│   │   ├── question_agent.py     # Generates interview questions
│   │   ├── interview_agent.py    # Conducts conversational interview
│   │   ├── evaluator_agent.py    # Scores answers, gives feedback
│   │   └── planner_agent.py      # Creates 4-week study plan
│   │
│   ├── rag/
│   │   └── vectorstore.py        # ChromaDB + sentence-transformers
│   │
│   ├── models/
│   │   └── llm_client.py         # Groq API client
│   │
│   ├── prompts/
│   │   └── prompts.py            # All LLM system prompts
│   │
│   ├── utils/
│   │   └── document_parser.py    # PDF/DOCX text extraction
│   │
│   └── main.py                   # FastAPI app + all routes
│
├── frontend/
│   └── app.py                    # Streamlit multi-page app
│
├── chroma_db/                    # ChromaDB persistent store
├── uploads/                      # Temp upload directory
├── requirements.txt
├── .env.example
├── run.py                        # Single-command startup
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/upload-and-analyze` | Upload resume + JD, runs all analysis agents |
| `POST` | `/api/evaluate-answer` | Evaluate a single interview answer |
| `GET`  | `/api/performance-report/{session_id}` | Get full performance report |
| `POST` | `/api/study-plan` | Generate personalized study plan |
| `GET`  | `/api/session/{session_id}` | Retrieve session data |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI |
| LLM | Groq (llama3-70b-8192) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector DB | ChromaDB |
| PDF Parsing | PyMuPDF (fitz) |
| DOCX Parsing | python-docx |

---

## Roadmap

- [x] Phase 1: Resume + JD analysis, gap computation, question generation
- [x] Phase 2: Mock interview with per-answer evaluation
- [x] Phase 3: Performance report + personalized study plan
- [ ] Phase 4: Voice interviews (Whisper STT + TTS)
- [ ] Phase 5: Progress tracking across sessions (PostgreSQL)
- [ ] Phase 6: LangGraph multi-agent orchestration

---

## Notes

- Sessions are stored in memory — they reset when the backend restarts. For persistence, replace the `sessions` dict in `backend/main.py` with a database.
- ChromaDB stores embeddings on disk in `chroma_db/` — this persists across restarts.
- The Groq free tier is sufficient for all features (fast Llama 3 70B inference).
