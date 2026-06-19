import json
from typing import Any

from config.settings import Config
from services.hrDatasetService import (
    detect_areas_from_profile,
    get_hr_questions,
    get_tech_focus_for_areas,
    HR_CATEGORY_LABELS_ES,
)

VALID_AREAS = {
    "frontend",
    "backend",
    "fullstack",
    "ciencia_datos",
    "bases_datos",
}

AREA_LABELS_ES = {
    "frontend": "Frontend",
    "backend": "Backend",
    "fullstack": "Full Stack",
    "ciencia_datos": "Ciencia de Datos",
    "bases_datos": "Bases de Datos",
}


def normalize_calibration(
    areas: list[str] | None,
    mode: str | None,
    profile: dict | None = None,
) -> tuple[list[str], str]:
    mode = (mode or "areas").strip().lower()
    cleaned = [a.strip().lower() for a in (areas or []) if a.strip().lower() in VALID_AREAS]

    if mode == "libre" or not cleaned:
        detected = detect_areas_from_profile(profile or {})
        return detected, "libre"

    return cleaned, "areas"


def filter_tech_focus_by_profile(tech_focus: list[str], profile: dict) -> list[str]:
    """Filtra las tecnologías de calibración para priorizar solo las que aparecen en el CV."""
    profile_text = " ".join([
        str(profile.get("titulo", "")),
        str(profile.get("resumen", "")),
        str(profile.get("experiencia", "")),
        " ".join(profile.get("stack_tecnologico", []) or []),
        " ".join(profile.get("backend", []) or []),
        " ".join(profile.get("frontend", []) or []),
        " ".join(profile.get("bases_datos", []) or []),
    ]).lower()
    
    filtered = []
    for tech in tech_focus:
        tech_lower = tech.lower()
        # Coincidencia básica de palabra clave
        if tech_lower in profile_text:
            filtered.append(tech)
            
    if not filtered:
        # Fallback al stack explícito del candidato si la calibración no coincide
        explicit_stack = (
            (profile.get("stack_tecnologico") or []) +
            (profile.get("backend") or []) +
            (profile.get("frontend") or []) +
            (profile.get("bases_datos") or [])
        )
        filtered = list(dict.fromkeys(explicit_stack))
        
    return filtered


def build_interview_prompt(
    candidate_data: Any,
    calibration_areas: list[str] | None = None,
    calibration_mode: str | None = None,
) -> str:
    profile = candidate_data if isinstance(candidate_data, dict) else {}
    areas, mode = normalize_calibration(calibration_areas, calibration_mode, profile)
    count = Config.INTERVIEW_QUESTIONS_COUNT
    hr_count = max(2, count // 3)
    tech_count = count - hr_count

    tech_focus = get_tech_focus_for_areas(areas)
    tech_focus = filter_tech_focus_by_profile(tech_focus, profile)
    hr_samples = get_hr_questions(hr_count, areas)

    area_labels = [AREA_LABELS_ES.get(a, a) for a in areas]
    hr_examples = "\n".join(
        f'- [{s.get("category_es", "RRHH")}] {s["question"]}'
        for s in hr_samples
    )

    if isinstance(candidate_data, dict):
        compact = {k: v for k, v in candidate_data.items() if v not in (None, "", [], {})}
        candidate_str = json.dumps(compact, ensure_ascii=False)
    else:
        candidate_str = str(candidate_data or "")[:2000]

    mode_desc = (
        "Modo libre: calibra las preguntas técnicas según el perfil detectado en el CV."
        if mode == "libre"
        else f"Áreas seleccionadas: {', '.join(area_labels)}."
    )

    # Si no hay tecnologías detectadas, usar término genérico
    tech_list_str = ", ".join(tech_focus[:12]) if tech_focus else "desarrollo de software"

    return f"""Eres un Tech Lead Senior y especialista en Recursos Humanos. Genera exactamente {count} preguntas para una entrevista de trabajo realista.

{mode_desc}

Perfil del candidato:
{candidate_str}

INSTRUCCIONES DE CALIBRACIÓN:
- Genera {tech_count} preguntas TÉCNICAS personalizadas según el perfil y las áreas: {', '.join(area_labels)}.
- Genera {hr_count} preguntas de RECURSOS HUMANOS (comportamentales, situacionales, motivación, trabajo en equipo).
- Las preguntas técnicas deben cubrir prioritariamente tecnologías presentes en el perfil del candidato: {tech_list_str}.
- NO generes preguntas sobre lenguajes o tecnologías que no estén mencionadas en el perfil (por ejemplo, si el candidato es especialista en TypeScript y React, no le preguntes sobre Python).
- Las preguntas HR deben ser similares en estilo a estas del dataset de entrevistas (pero 100% en español):
{hr_examples}

Categorías HR a considerar: {', '.join(HR_CATEGORY_LABELS_ES.values())}.

REGLAS:
- Cada pregunta debe ser breve, clara y redactada 100% en español latino.
- Alterna entre preguntas técnicas y de RRHH (no agrupes todas del mismo tipo).
- Personaliza según experiencia, stack y rol del candidato.
- Incluye el campo "type": "technical" o "hr" en cada pregunta.

Responde SOLO un JSON válido, sin texto adicional:
[
  {{"id": 1, "question": "...", "type": "technical"}},
  {{"id": 2, "question": "...", "type": "hr"}}
]"""


def get_relevant_fields(areas: list[str], profile: dict | None = None) -> set[str]:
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


def build_evaluation_prompt(
    candidate_profile: str,
    answers: str,
    calibration_areas: list[str] | None = None,
    calibration_mode: str | None = None,
) -> str:
    profile_dict: dict = {}
    try:
        profile_dict = json.loads(candidate_profile) if isinstance(candidate_profile, str) else {}
    except Exception:
        pass

    areas, mode = normalize_calibration(calibration_areas, calibration_mode, profile_dict)
    area_labels = [AREA_LABELS_ES.get(a, a) for a in areas]

    role_desc = (
        f"Entrevista calibrada en modo libre según el CV del candidato "
        f"(áreas detectadas: {', '.join(area_labels)})."
        if mode == "libre"
        else f"Entrevista calibrada para: {', '.join(area_labels)}."
    )

    relevant_fields = get_relevant_fields(areas, profile_dict)

    # Construir instrucciones de puntuación detalladas
    score_rules = []
    json_fields = []
    for field in ["score_backend", "score_frontend", "score_bases_datos", "score_api_rest", "score_python"]:
        if field in relevant_fields:
            score_rules.append(f'- `{field}`: Evaluar de 0 a 10 según las respuestas del candidato (área relevante).')
            json_fields.append(f'  "{field}": 0,')
        else:
            score_rules.append(f'- `{field}`: Colocar obligatoriamente `null` (no aplica para este perfil/calibración).')
            json_fields.append(f'  "{field}": null,')

    score_rules_str = "\n".join(score_rules)
    json_fields_str = "\n".join(json_fields)

    return f"""Eres un evaluador técnico estricto y especialista en RRHH para entrevistas de trabajo.

{role_desc}

Analiza el perfil y las respuestas del candidato. Evalúa tanto competencias técnicas como blandas (comunicación, trabajo en equipo, motivación).

REGLAS DE COHERENCIA (obligatorias):
1. Todos los puntajes van de 0 a 10 (10 = experto, 0 = sin conocimiento).
2. Puntuación por campos:
{score_rules_str}
3. Evalúa respuestas de RRHH según claridad, ejemplos concretos y autenticidad.
4. "areas_dominio" solo incluye competencias demostradas en las respuestas del candidato.
5. "areas_mejorar" y "debilidades" deben ser específicas según respuestas incorrectas o vagas.
6. "veredicto" solo puede ser "APTO" si score_general >= 7, porcentaje_domino >= 70, y no hay debilidades críticas en su stack principal.
7. Si las respuestas son vagas, incorrectas o muy básicas, el veredicto debe ser "NO APTO".
8. No contradigas fortalezas con debilidades.
9. NO evalúes ni menciones tecnologías o lenguajes que no estén presentes en el perfil del candidato o en las preguntas realizadas.
10. Toda la evaluación (fortalezas, debilidades, recomendaciones, veredicto) debe estar redactada 100% en español formal y profesional.
11. Evalúa al candidato ÚNICAMENTE según el rol y las áreas calibradas: {', '.join(area_labels)}. NO menciones debilidades ni recomiendes mejorar en tecnologías, lenguajes o áreas que no forman parte de las áreas evaluadas. (Por ejemplo, si el candidato es un Ingeniero de Datos y la entrevista se enfocó en Bases de Datos, no listes 'poca experiencia en desarrollo frontend o desarrollo web' como debilidad).

ESCALA DE REFERENCIA:
- 0-3: Sin dominio o respuestas incorrectas
- 4-5: Conocimiento básico, respuestas incompletas
- 6-7: Nivel intermedio, respuestas aceptables
- 8-10: Dominio sólido, respuestas precisas con ejemplos

Perfil del candidato:
{candidate_profile}

Respuestas de la entrevista:
{answers}

Responde SOLO JSON válido en español:
{{
  "score_general": 0,
{json_fields_str}
  "porcentaje_domino": 0,
  "areas_dominio": [],
  "areas_mejorar": [],
  "fortalezas": [],
  "debilidades": [],
  "recomendaciones": [],
  "veredicto": "NO APTO"
}}

Calcula porcentaje_domino como score_general * 10 (ej: score 6.5 = 65%).
No repitas la plantilla. Evalúa con rigor según las respuestas reales."""
