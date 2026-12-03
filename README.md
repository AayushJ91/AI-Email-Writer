# AI Email Writer

An end-to-end AI-powered email drafting and refinement web application built with **FastAPI**, **LangChain**, and **Groq**, paired with a lightweight **HTML/CSS/JavaScript** frontend. Generate structured emails from brief context, manually tweak drafts inline, iterate with AI regeneration feedback, and switch between draft versions seamlessly.

## Live Demo

- **Frontend (Vercel):** https://ai-email-writer-frontend.vercel.app
- **Backend API (Render):** https://ai-email-writer-9qlf.onrender.com
- **API Docs (Swagger UI):** https://ai-email-writer-9qlf.onrender.com/docs

> **Note:** The backend is hosted on Render's free tier and may take 30–50 seconds to wake up on the first request after inactivity.

---

## Features

- **Structured Email Generation:** Returns a clean, validated `subject`, `body`, and `closure` using Pydantic schemas and LangChain's `.with_structured_output()`.
- **Tone Control:** Supports `Formal`, `Neutral`, and `Informal` tones.
- **AI Regeneration with Feedback:** Refine any generated draft by providing targeted instructions (e.g., *"Make it shorter and warmer"*).
- **Draft Version History:** Navigate back and forth between generated and regenerated drafts (`Prev` / `Next`) with `localStorage` persistence.
- **Inline Manual Tweaking:** Edit the generated subject, body, or closure directly in the UI—edits stay synced with the active draft and carry over into subsequent regenerations.
- **One-Click Copy & Health Checks:** Copy the formatted email to clipboard and monitor backend/LLM connectivity (`/health` and `/health/llm`).

---

## Architecture

![Architecture Diagram](./Architecture.png)

1. **Frontend** collects `context`, `tone`, and optional `details`, manages draft version history (`versions` + `currentIndex`), and supports inline manual tweaking.
2. **Backend (FastAPI)** validates payloads with Pydantic, formats system/human prompts via LangChain `ChatPromptTemplate`, and invokes **Groq** (`ChatGroq`) with structured output enforcement.
3. **Regeneration Flow** sends the current draft (`previous_email`) alongside user feedback (`addons`) so the LLM revises the existing email rather than starting from scratch.

---

## Tech Stack

- **Backend:** Python 3.11, FastAPI, Pydantic v2, LangChain (`langchain-core`, `langchain-groq`), Groq API, `python-dotenv`, Uvicorn
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Fetch API + `localStorage`)
- **Deployment:** Render (Backend), Vercel (Frontend)

---

## Project Structure

```text
Email-Writer/
├── Architecture.png
├── README.md
├── backend/
│   ├── main.py                  # FastAPI app, CORS, and health endpoints
│   ├── requirements.txt         # Python dependencies
│   ├── routes/
│   │   └── email.py             # /email/generate and /email/regenerate routes
│   ├── schemas/
│   │   └── email_schemas.py     # Pydantic request and structured output models
│   └── services/
│       ├── email.py             # ChatGroq client, chains, and LLM health check
│       └── llm_prompt.py        # LangChain ChatPromptTemplate definitions
└── frontend/
    ├── index.html               # UI layout
    ├── styles.css               # Styling
    └── app.js                   # API integration, draft history, and state sync
```

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Root status message |
| `GET` | `/health` | Backend health check |
| `GET` | `/health/llm` | Verifies live connectivity to Groq LLM |
| `POST` | `/email/generate` | Generates a structured email (`EmailOutput`) |
| `POST` | `/email/regenerate` | Revises an existing draft using `addons` feedback |

### Example: `POST /email/generate`

**Request:**
```json
{
  "context": "Requesting 2 days of sick leave starting tomorrow",
  "tone": "Formal",
  "details": "Mention that urgent tasks are handed over to Priya"
}
```

**Response:**
```json
{
  "subject": "Sick Leave Request for Tomorrow and Next Day",
  "body": "Dear [Manager's Name],\n\nI am writing to inform you that I am unwell and would like to request two days of sick leave starting tomorrow. During my absence, I have handed over all urgent tasks to Priya to ensure continuity.\n\nThank you for your understanding.",
  "closure": "Sincerely,\n[Your Name]"
}
```

---

## Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/Email-Writer.git
cd Email-Writer
```

### 2. Run the Backend
```bash
cd backend
python -m venv .venv

# Windows
.\.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Create a `backend/.env` file:
```env
LLM_API_KEY=your_groq_api_key
LLM_MODEL=llama-3.3-70b-versatile
```

Start the FastAPI server:
```bash
uvicorn main:app --reload
```
The API will be available at `http://127.0.0.1:8000` (Swagger docs at `http://127.0.0.1:8000/docs`).

### 3. Run the Frontend
In [frontend/app.js](frontend/app.js), set `API_BASE` to `http://127.0.0.1:8000` for local testing, then serve the `frontend/` directory:
```bash
cd frontend
python -m http.server 5500
```
Open `http://127.0.0.1:5500` in your browser.

---

## Deployment

- **Backend (Render):** Root directory `backend`, build command `pip install -r requirements.txt`, start command `uvicorn main:app --host 0.0.0.0 --port $PORT`, with `LLM_API_KEY` and `LLM_MODEL` configured in Environment Variables.
- **Frontend (Vercel):** Root directory `frontend`, framework preset `Other`, with `API_BASE` in `frontend/app.js` pointing to the deployed Render URL.
