import re

PYTHON_ECOSYSTEM = ("python", "flask", "fastapi", "django")
BACKEND_KEYWORDS = ("backend", "flask", "fastapi", "django", "api", "rest", "python")
CRITICAL_SCORES = (
    ("score_backend", 6.0),
    ("score_python", 6.0),
    ("score_bases_datos", 5.0),
    ("score_api_rest", 5.0),
)

SCORE_FIELDS = (
    "score_backend",
    "score_frontend",
    "score_bases_datos",
    "score_api_rest",
    "score_python",
)

WEIGHTS = {
    "score_backend": 0.30,
    "score_frontend": 0.15,
    "score_bases_datos": 0.20,
    "score_api_rest": 0.15,
    "score_python": 0.20,
}


def _to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _clamp_score(value):
    return round(max(0.0, min(10.0, _to_float(value))), 1)


def _normalize_list(items):
    if not isinstance(items, list):
        return []
    return [str(item).strip() for item in items if str(item).strip()]


def _text_contains_any(text, keywords):
    lowered = text.lower()
    return any(keyword in lowered for keyword in keywords)


def _mentions_python_strength(text):
    lowered = text.lower()
    if "python" not in lowered:
        return False
    positive = ("avanzado", "dominio", "experto", "sólido", "solido", "alto")
    return any(word in lowered for word in positive)


def _frameworks_weak(evaluation):
    combined = " ".join(
        _normalize_list(evaluation.get("areas_mejorar", []))
        + _normalize_list(evaluation.get("debilidades", []))
    ).lower()
    return any(fw in combined for fw in ("flask", "fastapi", "django"))


def _recalculate_general(evaluation):
    total = 0.0
    weight_sum = 0.0
    for field, weight in WEIGHTS.items():
        score = evaluation.get(field)
        if score is not None:
            total += score * weight
            weight_sum += weight
    if weight_sum == 0:
        return 0.0
    return round(total / weight_sum, 1)


def _fix_coherence(evaluation):
    if _frameworks_weak(evaluation):
        evaluation["areas_dominio"] = [
            area for area in _normalize_list(evaluation.get("areas_dominio", []))
            if not _text_contains_any(area, PYTHON_ECOSYSTEM)
        ]
        evaluation["fortalezas"] = [
            item for item in _normalize_list(evaluation.get("fortalezas", []))
            if not _mentions_python_strength(item)
        ]

    score_python = evaluation.get("score_python")
    if score_python is not None and score_python < 6:
        evaluation["areas_dominio"] = [
            area for area in _normalize_list(evaluation.get("areas_dominio", []))
            if "python" not in area.lower()
        ]
        evaluation["fortalezas"] = [
            item for item in _normalize_list(evaluation.get("fortalezas", []))
            if not _mentions_python_strength(item)
        ]

    score_backend = evaluation.get("score_backend")
    if score_backend is not None and score_backend < 6:
        evaluation["areas_dominio"] = [
            area for area in _normalize_list(evaluation.get("areas_dominio", []))
            if not _text_contains_any(area, BACKEND_KEYWORDS)
        ]

    score_frontend = evaluation.get("score_frontend")
    if score_frontend is not None and score_frontend < 6:
        frontend_kw = ("react", "frontend", "javascript", "css", "html", "vue", "angular")
        evaluation["areas_dominio"] = [
            area for area in _normalize_list(evaluation.get("areas_dominio", []))
            if not _text_contains_any(area, frontend_kw)
        ]

    score_bases_datos = evaluation.get("score_bases_datos")
    if score_bases_datos is not None and score_bases_datos < 5:
        db_kw = ("sql", "mysql", "postgresql", "postgres", "base de datos", "bases de datos")
        evaluation["areas_dominio"] = [
            area for area in _normalize_list(evaluation.get("areas_dominio", []))
            if not _text_contains_any(area, db_kw)
        ]

    return evaluation


def _determine_verdict(evaluation):
    score_general = evaluation.get("score_general", 0)
    porcentaje = evaluation.get("porcentaje_domino", 0)

    # Solo falla críticamente si el campo existe, no es None y es menor al mínimo
    critical_fail = False
    for field, minimum in CRITICAL_SCORES:
        val = evaluation.get(field)
        if val is not None and val < minimum:
            critical_fail = True
            break

    score_python = evaluation.get("score_python")
    if _frameworks_weak(evaluation) and score_python is not None and score_python < 7:
        critical_fail = True

    is_apto = (
        score_general >= 7.0
        and porcentaje >= 70
        and not critical_fail
    )

    return "APTO" if is_apto else "NO APTO"


def get_relevant_fields(areas, profile=None):
    relevant = set()
    has_python = False
    
    if profile and isinstance(profile, dict):
        profile_text = " ".join([
            str(profile.get("nombre", "")),
            str(profile.get("titulo", "")),
            str(profile.get("resumen", "")),
            str(profile.get("experiencia", "")),
            " ".join(profile.get("stack_tecnologico", []) or []),
            " ".join(profile.get("backend", []) or []),
            " ".join(profile.get("frontend", []) or []),
            " ".join(profile.get("bases_datos", []) or []),
        ]).lower()
        if "python" in profile_text:
            has_python = True

    if not areas:
        areas = ["fullstack"]

    for area in areas:
        area_clean = area.strip().lower()
        if area_clean == "frontend":
            relevant.add("score_frontend")
        elif area_clean == "backend":
            relevant.add("score_backend")
            relevant.add("score_api_rest")
            if has_python:
                relevant.add("score_python")
        elif area_clean == "bases_datos":
            relevant.add("score_bases_datos")
        elif area_clean == "ciencia_datos":
            relevant.add("score_bases_datos")
            if has_python:
                relevant.add("score_python")
        elif area_clean == "fullstack":
            relevant.add("score_frontend")
            relevant.add("score_backend")
            relevant.add("score_api_rest")
            relevant.add("score_bases_datos")
            if has_python:
                relevant.add("score_python")
                
    return relevant


def normalize_evaluation(evaluation, areas=None, profile=None):
    if not isinstance(evaluation, dict):
        return {
            "score_general": 0,
            "porcentaje_domino": 0,
            "veredicto": "NO APTO",
            "areas_dominio": [],
            "areas_mejorar": ["Evaluación no disponible"],
            "fortalezas": [],
            "debilidades": [],
            "recomendaciones": [],
        }

    result = dict(evaluation)

    # Forzar a None todos los campos que no correspondan a las áreas de calibración y stack del candidato
    relevant = get_relevant_fields(areas or [], profile)
    for field in SCORE_FIELDS:
        if field not in relevant:
            result[field] = None

    for field in SCORE_FIELDS:
        if field in result and result[field] is not None:
            result[field] = _clamp_score(result[field])

    result["score_general"] = _recalculate_general(result)
    result["porcentaje_domino"] = round(result["score_general"] * 10)

    for key in ("areas_dominio", "areas_mejorar", "fortalezas", "debilidades", "recomendaciones"):
        result[key] = _normalize_list(result.get(key, []))

    result = _fix_coherence(result)
    result["veredicto"] = _determine_verdict(result)

    return result
