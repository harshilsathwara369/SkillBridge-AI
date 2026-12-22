"""Dictionary based skill extraction (transparent, editable via skills.json)."""
import json
import re
from functools import lru_cache
from pathlib import Path

SKILLS_FILE = Path(__file__).resolve().parent.parent / "skills.json"


@lru_cache(maxsize=1)
def load_skills() -> list[dict]:
    with open(SKILLS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)["skills"]


@lru_cache(maxsize=1)
def skill_categories() -> dict[str, str]:
    return {item["name"]: item["category"] for item in load_skills()}


def _compile(term: str):
    case_sensitive = term.startswith("=")
    raw = term[1:] if case_sensitive else term
    # Keep punctuation in technical names (C++, C#, Node.js) meaningful.
    pattern = r"(?<![A-Za-z0-9+#.])" + re.escape(raw) + r"(?![A-Za-z0-9+#]|\.[A-Za-z0-9])"
    if raw.upper() == "R":
        pattern = r"(?<![A-Za-z0-9+#&/])R(?![A-Za-z0-9+#&/])"
    return re.compile(pattern, 0 if case_sensitive else re.IGNORECASE)


@lru_cache(maxsize=1)
def _compiled():
    compiled = []
    for item in load_skills():
        terms = [item["name"], *item.get("aliases", [])]
        # The canonical name of C / R must be case sensitive.
        if item["name"] in {"C", "R"}:
            terms[0] = "=" + item["name"]
        compiled.append((item, [_compile(t) for t in terms]))
    return compiled


def extract_skills(text: str) -> list[dict]:
    """Return [{name, category, mentions}] for every supported skill found in text."""
    if not text:
        return []
    found = []
    for item, patterns in _compiled():
        mentions = sum(len(p.findall(text)) for p in patterns)
        if mentions:
            found.append({"name": item["name"], "category": item["category"], "mentions": mentions})
    return found
