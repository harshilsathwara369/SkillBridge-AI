# SkillBridge AI — Resume Skill-Gap Analyzer & 30-Day Roadmap

React + Vite frontend · FastAPI backend · Google Gemini · SQLite history

## Features
- Upload a **PDF / DOCX / TXT** resume (drag & drop) or paste the text
- Skill extraction from a **100+ skill dictionary** (`backend/skills.json`, easily editable, alias aware: `ReactJS`→React, `Postgres`→PostgreSQL ...)
- Job description match % (falls back to a **role profile** when the JD is empty/thin) for 11 roles
- Matched / missing (with High/Medium/Low priority) / extra skills + **category-wise chart**
- **Resume quality score (0–100)**: contact info, sections, length, action verbs, quantified impact + tips
- **Gemini AI** skill recommendations and a 30-day roadmap; automatic model fallback and a built-in **offline engine** if Gemini is unavailable — the demo never breaks
- Roadmap **progress tracking**, downloadable report (.md) and Print / Save as PDF
- **History** of past analyses (SQLite; resume text is never stored)
- Privacy: only skill *names* are sent to Gemini, never the resume text

## Run (Windows)
1. Backend key is already in `backend/.env` (or copy `backend/.env.example` to `backend/.env` and add yours).
2. Double-click **start-all.bat** (opens backend + frontend, then the browser at http://localhost:5173).

Manual:
```powershell
cd backend; python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
uvicorn main:app --reload --port 8000
# new terminal
cd frontend; npm install; npm run dev
```
macOS/Linux: `./start.sh`. API docs: http://127.0.0.1:8000/docs

## Tests
`cd backend && pytest -q tests`

## API
`POST /api/resume/upload` · `POST /api/analysis/full` · `POST /api/skills/extract` · `POST /api/recommendations/generate` · `GET /api/roles` · `GET|DELETE /api/history[/id]` · `GET /health`

## Gemini check
Settings page → **Test Gemini connection** shows the exact reason if Gemini fails (it tries the Developer API and Vertex AI express mode).

## Security
Never commit `backend/.env` (already in `.gitignore`). **Delete `backend/.env` before submitting or uploading to GitHub**, and rotate the key afterwards.

## Limitations
Skill detection is dictionary based (text presence, not proficiency). Scanned PDFs need OCR or pasted text.
