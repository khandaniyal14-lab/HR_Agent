MAX_STORED_RESUME_CHARS = 50_000
MAX_PROMPT_RESUME_CHARS = 12_000
MAX_PDF_PAGES = 20


def clip_resume_text(text: str | None, limit: int = MAX_STORED_RESUME_CHARS) -> str:
    value = text or ""
    if len(value) <= limit:
        return value
    return value[:limit]


def prompt_resume_text(text: str | None) -> str:
    value = text or ""
    if len(value) <= MAX_PROMPT_RESUME_CHARS:
        return value
    return value[:MAX_PROMPT_RESUME_CHARS] + "\n[Resume truncated for screening.]"


def _text(value, limit: int) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        value = str(value)
    return value.strip()[:limit]


def _string_list(value, limit: int, item_limit: int) -> list[str]:
    if isinstance(value, str):
        value = [part.strip() for part in value.replace(";", ",").split(",")]
    if not isinstance(value, list):
        return []
    items = []
    for item in value:
        if isinstance(item, str) and item.strip():
            items.append(item.strip()[:item_limit])
        if len(items) >= limit:
            break
    return items


def _objects(value, fields: tuple[str, ...], limit: int) -> list[dict]:
    if not isinstance(value, list):
        return []
    rows = []
    for item in value:
        if isinstance(item, dict):
            rows.append({field: _text(item.get(field), 400) for field in fields})
        if len(rows) >= limit:
            break
    return rows


def _score(value) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        raise ValueError("AI score was not a number")
    if score != score or score in (float("inf"), float("-inf")):
        raise ValueError("AI score was not a number")
    return max(0.0, min(100.0, score))


def validate_profile(result) -> dict:
    if not isinstance(result, dict):
        raise ValueError("AI response was not an object")
    return {
        "name": _text(result.get("name"), 120),
        "email": _text(result.get("email"), 200),
        "phone": _text(result.get("phone"), 40),
        "skills": _string_list(result.get("skills"), 20, 80),
        "projects": _objects(result.get("projects"), ("name", "summary"), 8),
        "experience": _objects(result.get("experience"), ("company", "duration", "summary"), 8),
    }


def validate_screening(result) -> dict:
    profile = validate_profile(result)
    profile.update({
        "score": _score(result.get("score", 0)),
        "reason": _text(result.get("reason"), 1000),
        "strengths": _string_list(result.get("strengths"), 8, 240),
        "weaknesses": _string_list(result.get("weaknesses"), 8, 240),
    })
    if profile["score"] > 50 and (not profile["strengths"] or not profile["weaknesses"]):
        raise ValueError("A score above 50 requires at least one strength and one weakness")
    return profile
