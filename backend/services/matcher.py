from collections import defaultdict

from .roles import baseline_for
from .skill_extractor import extract_skills, skill_categories


def _priority(mentions: int, in_role_baseline: bool) -> str:
    score = mentions + (2 if in_role_baseline else 0)
    return "High" if score >= 4 else "Medium" if score >= 2 else "Low"


def compare_skills(resume_text: str, job_description: str, target_role: str) -> dict:
    resume = {s["name"]: s for s in extract_skills(resume_text)}
    job = {s["name"]: s for s in extract_skills(job_description)}
    baseline = baseline_for(target_role)

    used_role_baseline = False
    if len(job) < 3:
        # Job description is missing or too thin: fall back to the selected role profile.
        used_role_baseline = True
        cats = skill_categories()
        job = {name: {"name": name, "category": cats.get(name, "Other"), "mentions": 1} for name in baseline}

    required = set(job)
    matched = sorted(required & set(resume))
    missing = sorted(required - set(resume))
    extra = sorted(set(resume) - required)

    missing_details = sorted(
        (
            {
                "name": name,
                "category": job[name]["category"],
                "mentions": job[name]["mentions"],
                "priority": _priority(job[name]["mentions"], name in baseline),
            }
            for name in missing
        ),
        key=lambda d: ({"High": 0, "Medium": 1, "Low": 2}[d["priority"]], -d["mentions"], d["name"]),
    )

    by_category = defaultdict(lambda: {"required": 0, "matched": 0})
    for name in required:
        by_category[job[name]["category"]]["required"] += 1
        if name in resume:
            by_category[job[name]["category"]]["matched"] += 1
    category_breakdown = [
        {
            "category": cat,
            "required": v["required"],
            "matched": v["matched"],
            "percentage": round(v["matched"] / v["required"] * 100),
        }
        for cat, v in sorted(by_category.items())
    ]

    total = len(required)
    percentage = round(len(matched) / total * 100, 2) if total else 0.0
    if used_role_baseline:
        message = (
            f"The job description had few recognisable skills, so the standard {target_role} profile was used instead."
        )
    else:
        message = "Analysis completed."

    return {
        "total_required_skills": total,
        "matched_skills": matched,
        "missing_skills": missing,
        "missing_details": missing_details,
        "extra_skills": extra,
        "match_percentage": percentage,
        "category_breakdown": category_breakdown,
        "resume_skills_detected": sorted(resume),
        "used_role_baseline": used_role_baseline,
        "message": message,
    }
