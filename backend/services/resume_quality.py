"""Lightweight, explainable resume quality checks (not a real ATS, but a useful signal)."""
import re

SECTIONS = {
    "Summary / Objective": r"\b(summary|objective|profile|about me)\b",
    "Education": r"\beducation\b|\bb\.?tech\b|\bb\.?e\.?\b|\bbachelor",
    "Experience / Internship": r"\b(experience|internship|intern|employment|work history)\b",
    "Projects": r"\bprojects?\b",
    "Skills": r"\b(technical )?skills\b",
    "Certifications / Achievements": r"\b(certifications?|certificates?|achievements?|awards?)\b",
}
ACTION_VERBS = (
    "built developed designed implemented created led improved optimized optimised deployed automated "
    "integrated analyzed analysed managed launched reduced increased engineered architected tested "
    "collaborated delivered migrated refactored"
).split()


def analyze_resume_quality(text: str) -> dict:
    lower = text.lower()
    words = re.findall(r"\b\w+\b", text)
    word_count = len(words)

    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text))
    has_phone = bool(re.search(r"(\+?\d[\d\s().-]{8,}\d)", text))
    has_linkedin = "linkedin.com" in lower
    has_github = "github.com" in lower
    sections = {name: bool(re.search(p, lower)) for name, p in SECTIONS.items()}
    verbs_used = sorted({v for v in ACTION_VERBS if re.search(rf"\b{v}\b", lower)})
    numbers = len(re.findall(r"\b\d+(?:\.\d+)?\s?(?:%|\+|x|k|users|projects|ms)\b|\b\d{2,}\b", lower))

    score = 0
    tips: list[str] = []

    contact_points = sum([has_email, has_phone, has_linkedin, has_github])
    score += contact_points * 5  # 20
    if not has_email:
        tips.append("Add a professional email address.")
    if not has_phone:
        tips.append("Add a phone number so recruiters can reach you.")
    if not has_linkedin:
        tips.append("Add your LinkedIn profile link.")
    if not has_github:
        tips.append("Add your GitHub link so recruiters can see your code.")

    present = sum(sections.values())
    score += round(present / len(sections) * 30)  # 30
    for name, ok in sections.items():
        if not ok:
            tips.append(f"Add a clear '{name}' section.")

    if 250 <= word_count <= 900:
        score += 20
    elif 150 <= word_count < 250 or 900 < word_count <= 1200:
        score += 10
        tips.append("Aim for roughly 300-800 words so the resume is complete but easy to scan.")
    else:
        tips.append("Your resume length is unusual - aim for roughly 300-800 words.")

    score += min(len(verbs_used), 6) * 3  # 18
    if len(verbs_used) < 4:
        tips.append("Start bullet points with strong action verbs (Built, Developed, Optimized, Deployed).")

    score += min(numbers, 4) * 3  # 12
    if numbers < 3:
        tips.append("Quantify your impact (for example: 'reduced load time by 30%', 'served 500+ users').")

    score = max(0, min(100, score))
    label = "Excellent" if score >= 80 else "Good" if score >= 60 else "Needs work"
    return {
        "score": score,
        "label": label,
        "word_count": word_count,
        "contact": {"email": has_email, "phone": has_phone, "linkedin": has_linkedin, "github": has_github},
        "sections": sections,
        "action_verbs": verbs_used,
        "tips": tips[:6],
    }
