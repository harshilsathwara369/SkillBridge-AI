import os
import sys
from pathlib import Path

os.environ.pop("GEMINI_API_KEY", None)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pymupdf  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
from services import history  # noqa: E402
from services.skill_extractor import extract_skills  # noqa: E402

history.DB_PATH = Path(__file__).resolve().parent / "test.db"
client = TestClient(main.app)

RESUME = """Rahul Sharma
rahul@example.com | +91 98765 43210 | linkedin.com/in/rahul | github.com/rahul
Summary: Computer Engineering student.
Education: B.Tech Computer Engineering
Experience: Software Engineer Intern - Built REST APIs with Python and FastAPI, improved response time by 30%.
Projects: Developed a React + Node.js app with MongoDB and Git. Deployed with Docker.
Skills: Python, JavaScript, React.js, Node, MongoDB, Git, HTML5, CSS3, C++, OOP, Postgres
Certifications: AWS Cloud Practitioner"""
JD = "We need a Full Stack Developer: React, TypeScript, Node.js, Express, PostgreSQL, Docker, Kubernetes, AWS, Git, CI/CD, REST APIs. React experience is a must. Kubernetes is a plus."


def test_extract_edge_cases():
    names = {s["name"] for s in extract_skills("I know C++, C#, Node.js, R&D, Go to market, C and Golang")}
    assert {"C++", "C#", "Node.js", "C", "Go"} <= names
    assert "R" not in names
    assert "Java" not in {s["name"] for s in extract_skills("I know JavaScript")}


def test_health_and_roles():
    assert client.get("/health").json()["status"] == "healthy"
    assert len(client.get("/api/roles").json()["roles"]) >= 8


def test_upload_pdf_docx_txt():
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Python and React developer", fontsize=11)
    pdf = doc.tobytes()
    r = client.post("/api/resume/upload", files={"file": ("cv.pdf", pdf, "application/pdf")})
    assert r.status_code == 200 and "Python" in r.json()["resume_text"]
    r = client.post("/api/resume/upload", files={"file": ("cv.txt", b"Java and SQL", "text/plain")})
    assert r.status_code == 200
    from docx import Document
    import io
    d = Document(); d.add_paragraph("Docker and Git"); buf = io.BytesIO(); d.save(buf)
    r = client.post("/api/resume/upload", files={"file": ("cv.docx", buf.getvalue(), "application/octet-stream")})
    assert r.status_code == 200 and "Docker" in r.json()["resume_text"]
    assert client.post("/api/resume/upload", files={"file": ("cv.exe", b"x", "application/octet-stream")}).status_code == 400
    assert client.post("/api/resume/upload", files={"file": ("cv.pdf", b"notpdf", "application/pdf")}).status_code == 400


def test_full_analysis_offline_and_history():
    r = client.post("/api/analysis/full", json={"resume_text": RESUME, "job_description": JD, "target_role": "Full Stack Developer", "filename": "cv.pdf"})
    assert r.status_code == 200, r.text
    d = r.json()
    assert "React" in d["matched_skills"] and "Kubernetes" in d["missing_skills"] and "TypeScript" in d["missing_skills"]
    assert d["ai_source"] == "offline" and len(d["ai_recommendations"]["roadmap"]) == 30
    assert [x["day"] for x in d["ai_recommendations"]["roadmap"]] == list(range(1, 31))
    assert d["resume_quality"]["score"] > 50
    hid = d["id"]
    assert client.get(f"/api/history/{hid}").json()["match_percentage"] == d["match_percentage"]
    assert any(i["id"] == hid for i in client.get("/api/history").json()["items"])
    assert client.delete(f"/api/history/{hid}").json()["success"]
    assert client.get(f"/api/history/{hid}").status_code == 404


def test_thin_job_description_uses_role_baseline():
    d = client.post("/api/analysis/full", json={"resume_text": RESUME, "job_description": "", "target_role": "Data Analyst"}).json()
    assert d["used_role_baseline"] and d["total_required_skills"] >= 8


def test_no_gaps():
    d = client.post("/api/analysis/full", json={"resume_text": RESUME, "job_description": "Python, Git, React", "target_role": "Software Developer"}).json()
    assert d["missing_skills"] == [] and d["ai_recommendations"] is None
