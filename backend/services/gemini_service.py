import json
import logging
import os
import re

from schemas.recommendations import RecommendationResponse

log = logging.getLogger("skillbridge.gemini")


def gemini_configured() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def _models() -> list[str]:
    primary = os.getenv("GEMINI_MODEL", "gemini-flash-latest").strip()
    extra = [m.strip() for m in os.getenv("GEMINI_FALLBACK_MODELS", "gemini-3.8-flash,gemini-3-flash,gemini-2.5-flash-lite").split(",")]
    seen, ordered = set(), []
    for m in [primary, *extra]:
        if m and m not in seen:
            seen.add(m)
            ordered.append(m)
    return ordered


def _redact(text: str) -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return text.replace(key, "***") if key else text


def _clients(types):
    """Yield (label, client). Normal AI Studio keys use the Developer API; newer 'AQ.' Google Cloud
    keys may only work in Vertex AI express mode, so both are tried (GEMINI_BACKEND=auto|developer|vertex)."""
    from google import genai

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    mode = os.getenv("GEMINI_BACKEND", "auto").strip().lower()
    http = types.HttpOptions(timeout=90_000)
    if mode in ("auto", "developer"):
        yield "developer-api", genai.Client(api_key=api_key, http_options=http)
    if mode in ("auto", "vertex"):
        yield "vertex-express", genai.Client(vertexai=True, api_key=api_key, http_options=http)


def test_connection() -> list[dict]:
    """Tiny live test used by the Settings page. Never returns the key."""
    from google.genai import types

    results = []
    if not gemini_configured():
        return [{"backend": "-", "model": "-", "ok": False, "detail": "GEMINI_API_KEY is empty in backend/.env"}]
    for label, client in _clients(types):
        for model in _candidates(client):
            try:
                r = client.models.generate_content(model=model, contents="Reply with the single word OK")
                results.append({"backend": label, "model": model, "ok": True, "detail": (r.text or "").strip()[:40]})
                return results
            except Exception as exc:
                results.append({"backend": label, "model": model, "ok": False,
                                "detail": _redact(f"{type(exc).__name__}: {exc}")[:300]})
    return results


_SKIP = ("image", "tts", "audio", "live", "embed", "robotics", "computer-use", "veo", "imagen", "learnlm", "gemma")


def _discover(client) -> list[str]:
    """Ask Google which flash models this key can really use, newest first."""
    found = []
    try:
        for m in client.models.list():
            name = (m.name or "").replace("models/", "")
            actions = getattr(m, "supported_actions", None) or []
            if "flash" not in name or any(k in name for k in _SKIP):
                continue
            if actions and "generateContent" not in actions:
                continue
            version = tuple(float(x) for x in re.findall(r"\d+(?:\.\d+)?", name)[:2]) or (0.0,)
            found.append((version, "preview" not in name and "exp" not in name, name))
    except Exception as exc:
        log.warning("Could not list Gemini models: %s", _redact(str(exc))[:200])
    found.sort(reverse=True)
    return [n for _, _, n in found[:5]]


def _candidates(client):
    """Configured models first; if all of them fail, the discovered ones are tried lazily."""
    tried = set()
    for model in _models():
        tried.add(model)
        yield model
    for model in _discover(client):
        if model not in tried:
            tried.add(model)
            yield model


def _validate(result: RecommendationResponse) -> RecommendationResponse:
    result.roadmap.sort(key=lambda d: d.day)
    if [d.day for d in result.roadmap] != list(range(1, 31)):
        raise ValueError("Gemini did not return a complete 30-day roadmap.")
    if not result.skill_recommendations:
        raise ValueError("Gemini returned no skill recommendations.")
    return result


def _parse(response) -> RecommendationResponse:
    parsed = getattr(response, "parsed", None)
    if parsed:
        result = parsed if isinstance(parsed, RecommendationResponse) else RecommendationResponse.model_validate(parsed)
        return _validate(result)
    text = (getattr(response, "text", None) or "").strip()
    if not text:
        raise ValueError("Gemini returned an empty response.")
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.MULTILINE).strip()
    return _validate(RecommendationResponse.model_validate(json.loads(text)))


def generate_recommendations(target_role: str, existing_skills: list[str], missing_details: list[dict]) -> tuple[RecommendationResponse, str]:
    """Returns (recommendations, 'model via backend'). Raises RuntimeError (with a readable reason) if everything fails."""
    from google.genai import types

    if not gemini_configured():
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to backend/.env.")

    # Only skill names are sent to Gemini - never the resume text itself.
    missing_lines = "\n".join(f"- {m['name']} (priority hint: {m['priority']})" for m in missing_details)
    prompt = f"""You are a practical software-career mentor. Return a realistic, beginner-friendly plan.

Target role: {target_role}
Candidate's existing skills: {existing_skills}
Candidate's missing skills:
{missing_lines}

Requirements:
- Recommend ONLY the listed missing skills; do not invent extra gaps. Keep the priority hints unless you have a strong reason.
- For every missing skill give: priority (High, Medium or Low), a short reason, one beginner_action,
  1-3 practical project_ideas and 1-3 learning_resources (named, real, well-known resources or official docs; never fabricate courses).
- Build a practical 30-day roadmap that uses the existing skills as foundations.
- Include EXACTLY 30 roadmap entries with day numbers 1 through 30 (no gaps, no duplicates).
- Each day: a short topic, 1-3 actionable tasks and one concise expected_outcome.
- Finish the roadmap with a capstone project, a resume/GitHub update and interview practice.
- Set target_role to the target role and write a 2-sentence summary.
"""
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=RecommendationResponse,
        temperature=0.35,
        max_output_tokens=16000,
    )
    errors = []
    for label, client in _clients(types):
        for model in _candidates(client):
            try:
                response = client.models.generate_content(model=model, contents=prompt, config=config)
                return _parse(response), f"{model} via {label}"
            except Exception as exc:  # try the next model / backend
                msg = _redact(f"{type(exc).__name__}: {exc}")
                log.warning("Gemini %s/%s failed: %s", label, model, msg[:400])
                errors.append(f"{label}/{model}: {msg[:160]}")
    firsts, seen = [], set()
    for e in errors:  # first error of each backend is the most informative
        if e.split("/")[0] not in seen:
            seen.add(e.split("/")[0])
            firsts.append(e)
    raise RuntimeError(" || ".join(firsts) if firsts else "unknown error")
