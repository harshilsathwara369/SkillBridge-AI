import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

from schemas.requests import (  # noqa: E402
    FullAnalysisRequest,
    RecommendationRequest,
    SkillAnalysisRequest,
    SkillExtractionRequest,
)
from services import history  # noqa: E402
from services.fallback_recs import build_fallback_recommendations  # noqa: E402
from services.gemini_service import gemini_configured, generate_recommendations, test_connection  # noqa: E402
from services.matcher import compare_skills  # noqa: E402
from services.resume_parser import ResumeError, parse_resume  # noqa: E402
from services.resume_quality import analyze_resume_quality  # noqa: E402
from services.roles import baseline_for, role_names  # noqa: E402
from services.skill_extractor import extract_skills, load_skills  # noqa: E402

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("skillbridge")

app = FastAPI(
    title="SkillBridge AI API",
    description="Resume-based skill gap analysis, resume quality score and personalised 30-day learning roadmap.",
    version="2.0.0",
)

allowed_origins = [
    o.strip()
    for o in os.getenv("FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Welcome to SkillBridge AI API", "status": "running", "docs": "/docs"}


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "SkillBridge AI",
        "version": app.version,
        "gemini_configured": gemini_configured(),
        "gemini_model": os.getenv("GEMINI_MODEL", "gemini-flash-latest"),
        "supported_skills": len(load_skills()),
    }


@app.get("/api/gemini/test")
def gemini_test():
    """Live connection check shown on the Settings page (never exposes the key)."""
    results = test_connection()
    return {"ok": any(r["ok"] for r in results), "attempts": results}


@app.get("/api/roles")
def roles():
    return {"roles": [{"name": r, "baseline_skills": baseline_for(r)} for r in role_names()]}


@app.post("/api/resume/upload")
async def upload_resume(file: UploadFile = File(...)):
    filename = file.filename or ""
    content = await file.read(5 * 1024 * 1024 + 1)
    await file.close()
    try:
        text = parse_resume(filename, content)
    except ResumeError as err:
        raise HTTPException(status_code=err.status, detail=err.detail)
    return {
        "success": True,
        "filename": filename,
        "characters": len(text),
        "resume_text": text,
        "message": "Resume parsed successfully. The file itself is not stored on the server.",
    }


@app.post("/api/skills/extract")
def extract_skills_api(data: SkillExtractionRequest):
    skills = extract_skills(data.text)
    return {"total_skills": len(skills), "skills": skills}


@app.post("/api/analysis/create")
def create_skill_analysis(data: SkillAnalysisRequest):
    """Deterministic skill comparison only (no AI)."""
    return compare_skills(data.resume_text, data.job_description, "Software Developer")


def _recommend(role: str, existing: list[str], missing_details: list[dict]):
    """Gemini first; automatic offline fallback so the user always gets a plan."""
    if not missing_details:
        return None, "none", "", ""
    if gemini_configured():
        try:
            recs, model = generate_recommendations(role, existing, missing_details)
            return recs, "gemini", model, ""
        except Exception as exc:
            log.warning("Gemini unavailable, using offline engine: %s", exc)
            error = f"Gemini was unavailable ({str(exc)[:220]}), so the built-in offline engine generated this plan."
    else:
        error = "No Gemini API key configured - the built-in offline engine generated this plan."
    return build_fallback_recommendations(role, existing, missing_details), "offline", "", error


@app.post("/api/analysis/full")
def full_analysis(data: FullAnalysisRequest):
    """One call for the whole product: skill gap + resume quality + AI/offline roadmap, saved to history."""
    result = compare_skills(data.resume_text, data.job_description, data.target_role.strip())
    result["resume_quality"] = analyze_resume_quality(data.resume_text)
    result["target_role"] = data.target_role.strip()

    recs, source, model, note = _recommend(result["target_role"], result["matched_skills"], result["missing_details"])
    result["ai_recommendations"] = recs.model_dump() if recs else None
    result["ai_source"] = source
    result["ai_model"] = model
    result["ai_error"] = note

    result["id"] = history.save_analysis(result["target_role"], data.filename, result)
    return result


@app.post("/api/recommendations/generate")
def generate_ai_recommendations(data: RecommendationRequest):
    details = [{"name": s, "category": "Other", "mentions": 1, "priority": "Medium"} for s in data.missing_skills]
    recs, source, model, note = _recommend(data.target_role.strip(), data.existing_skills, details)
    return {"success": True, "source": source, "model": model, "note": note, "recommendations": recs.model_dump()}


@app.get("/api/history")
def list_history():
    return {"items": history.list_analyses()}


@app.get("/api/history/{analysis_id}")
def get_history_item(analysis_id: int):
    item = history.get_analysis(analysis_id)
    if not item:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return item


@app.delete("/api/history/{analysis_id}")
def delete_history_item(analysis_id: int):
    if not history.delete_analysis(analysis_id):
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return {"success": True}
