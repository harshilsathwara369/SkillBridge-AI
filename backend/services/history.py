"""Tiny SQLite store for past analyses. Resume text is NEVER stored - only results."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "skillbridge.db"


def _conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            target_role TEXT NOT NULL,
            filename TEXT,
            match_percentage REAL NOT NULL,
            payload TEXT NOT NULL
        )"""
    )
    return conn


def save_analysis(target_role: str, filename: str, result: dict) -> int:
    with _conn() as conn:
        cur = conn.execute(
            "INSERT INTO analyses (created_at, target_role, filename, match_percentage, payload) VALUES (?,?,?,?,?)",
            (datetime.now(timezone.utc).isoformat(timespec="seconds"), target_role, filename, result["match_percentage"], json.dumps(result)),
        )
        return cur.lastrowid


def list_analyses(limit: int = 50) -> list[dict]:
    with _conn() as conn:
        rows = conn.execute(
            "SELECT id, created_at, target_role, filename, match_percentage, payload FROM analyses ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    out = []
    for r in rows:
        p = json.loads(r["payload"])
        out.append({
            "id": r["id"], "created_at": r["created_at"], "target_role": r["target_role"], "filename": r["filename"],
            "match_percentage": r["match_percentage"], "matched": len(p.get("matched_skills", [])),
            "missing": len(p.get("missing_skills", [])), "ai_source": p.get("ai_source"),
        })
    return out


def get_analysis(analysis_id: int) -> dict | None:
    with _conn() as conn:
        row = conn.execute("SELECT id, created_at, target_role, payload FROM analyses WHERE id=?", (analysis_id,)).fetchone()
    if not row:
        return None
    result = json.loads(row["payload"])
    result.update({"id": row["id"], "created_at": row["created_at"], "target_role": row["target_role"]})
    return result


def delete_analysis(analysis_id: int) -> bool:
    with _conn() as conn:
        return conn.execute("DELETE FROM analyses WHERE id=?", (analysis_id,)).rowcount > 0
