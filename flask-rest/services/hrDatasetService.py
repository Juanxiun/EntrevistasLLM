import json
import random
from pathlib import Path
from typing import Any

from config.settings import Config

DATASET_PATH = Config.BASE_DIR / "utils" / "fineTuning" / "questions_dataset.json"
CACHE_PATH = Config.BASE_DIR / "utils" / "fineTuning" / "hr_questions_cache.json"

AREA_TO_ROLES: dict[str, list[str]] = {
    "frontend": ["Software Engineer", "UX Designer"],
    "backend": ["Software Engineer", "DevOps Engineer"],
    "fullstack": ["Software Engineer", "DevOps Engineer"],
    "ciencia_datos": ["Data Scientist"],
    "bases_datos": ["Software Engineer", "DevOps Engineer", "Data Scientist"],
}

AREA_TECH_FOCUS: dict[str, list[str]] = {
    "frontend": [
        "HTML", "CSS", "JavaScript", "TypeScript", "React", "Vue", "Angular",
        "accesibilidad", "responsive design", "UI/UX", "Webpack", "Vite",
    ],
    "backend": [
        "Python", "Java", "Node.js", "APIs REST", "microservicios", "Flask",
        "FastAPI", "Django", "Spring", "autenticación", "caché", "colas de mensajes",
    ],
    "fullstack": [
        "HTML", "CSS", "JavaScript", "Python", "APIs REST", "SQL", "Git",
        "arquitectura web", "despliegue", "CI/CD", "Flask", "React",
    ],
    "ciencia_datos": [
        "Python", "pandas", "NumPy", "scikit-learn", "machine learning",
        "estadística", "visualización de datos", "SQL", "modelado predictivo",
    ],
    "bases_datos": [
        "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "normalización",
        "índices", "optimización de consultas", "modelado relacional", "NoSQL",
    ],
}

HR_CATEGORIES = [
    "Adaptability",
    "Conflict Resolution",
    "Career Goals",
    "Team Collaboration",
    "Culture Fit",
    "Motivation",
    "Leadership",
    "Work Style",
]

HR_CATEGORY_LABELS_ES = {
    "Adaptability": "Adaptabilidad",
    "Conflict Resolution": "Resolución de conflictos",
    "Career Goals": "Objetivos profesionales",
    "Team Collaboration": "Trabajo en equipo",
    "Culture Fit": "Cultura organizacional",
    "Motivation": "Motivación",
    "Leadership": "Liderazgo",
    "Work Style": "Estilo de trabajo",
}


def _iter_dataset_items(max_items: int = 10000):
    """Lee el dataset JSON grande de forma incremental."""
    if not DATASET_PATH.exists():
        return

    decoder = json.JSONDecoder()
    with open(DATASET_PATH, "r", encoding="utf-8") as handle:
        handle.read(1)
        buffer = ""
        count = 0

        while count < max_items:
            chunk = handle.read(131072)
            if not chunk:
                break
            buffer += chunk

            while buffer:
                buffer = buffer.lstrip(" \t\n\r,")
                if not buffer or buffer.startswith("]"):
                    return
                try:
                    item, idx = decoder.raw_decode(buffer)
                    yield item
                    count += 1
                    buffer = buffer[idx:]
                    if count >= max_items:
                        return
                except json.JSONDecodeError:
                    break


def _build_cache(max_per_category: int = 25) -> dict[str, list[dict]]:
    """Construye caché local desde el dataset para consultas rápidas."""
    by_category: dict[str, list[dict]] = {cat: [] for cat in HR_CATEGORIES}
    by_role: dict[str, list[dict]] = {}

    for item in _iter_dataset_items():
        if not isinstance(item, dict):
            continue

        category = item.get("category", "")
        role = item.get("role", "")

        if category in by_category and len(by_category[category]) < max_per_category:
            by_category[category].append(item)

        if role:
            by_role.setdefault(role, [])
            if len(by_role[role]) < max_per_category:
                by_role[role].append(item)

        if all(len(v) >= max_per_category for v in by_category.values()):
            break

    return {"by_category": by_category, "by_role": by_role}


def _load_cache() -> dict[str, Any]:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass

    cache = _build_cache()
    try:
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        CACHE_PATH.write_text(
            json.dumps(cache, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass
    return cache


_cached_data: dict[str, Any] | None = None


def init_dataset_service():
    """Inicializa la caché en memoria del dataset de preguntas en el arranque."""
    global _cached_data
    print("[INFO] Inicializando servicio de dataset de preguntas (Fine Tuning)...")
    _cached_data = _load_cache()
    print("[INFO] Dataset de preguntas inicializado correctamente.")


def _translate_hr_question(question: str) -> str:
    """Traduce preguntas HR comunes al español latino."""
    translations = {
        "Tell me about a time you had to learn something completely new quickly.": (
            "Cuéntame sobre una ocasión en la que tuviste que aprender algo "
            "completamente nuevo en poco tiempo."
        ),
        "Describe a time you handled a difficult situation professionally.": (
            "Describe una situación difícil que hayas manejado de forma profesional."
        ),
        "Where do you see yourself in 5 years?": (
            "¿Dónde te ves profesionalmente en 5 años?"
        ),
        "Tell me about a conflict you had with a coworker and how you resolved it.": (
            "Cuéntame sobre un conflicto con un compañero de trabajo y cómo lo resolviste."
        ),
        "Why do you want to work here?": (
            "¿Por qué quieres trabajar en esta empresa?"
        ),
        "What motivates you in your work?": (
            "¿Qué te motiva en tu trabajo?"
        ),
        "Describe your ideal work environment.": (
            "Describe tu entorno de trabajo ideal."
        ),
        "Tell me about a time you worked in a team to achieve a goal.": (
            "Cuéntame sobre una ocasión en la que trabajaste en equipo para lograr un objetivo."
        ),
        "How do you handle stress and tight deadlines?": (
            "¿Cómo manejas el estrés y los plazos ajustados?"
        ),
        "Describe a time you showed leadership.": (
            "Describe una ocasión en la que demostraste liderazgo."
        ),
    }
    if question in translations:
        return translations[question]

    q = question.strip()
    if q.endswith("?"):
        return q
    return q


def is_english_text(text: str) -> bool:
    """Detecta si un texto contiene palabras comunes de preguntas en inglés."""
    text_lower = text.lower()
    english_words = {
        "you", "your", "what", "how", "why", "describe", "tell", "when",
        "time", "work", "manager", "conflict", "difficult", "situation",
        "professional", "goal", "achieve", "team", "motivated", "environment",
        "stress", "deadline", "leadership", "handle", "customer", "project",
        "experience", "challenge", "failure", "success"
    }
    # Limpiar signos de puntuación y dividir por palabras
    words = set(text_lower.replace("?", "").replace(".", "").replace(",", "").split())
    return not words.isdisjoint(english_words)


def get_hr_questions(count: int = 3, areas: list[str] | None = None) -> list[dict]:
    """Obtiene preguntas HR del dataset calibradas por área (garantizando 100% español)."""
    global _cached_data
    if _cached_data is None:
        _cached_data = _load_cache()
    by_category: dict[str, list] = _cached_data.get("by_category", {})
    by_role: dict[str, list] = _cached_data.get("by_role", {})

    pool: list[dict] = []
    for cat in HR_CATEGORIES:
        pool.extend(by_category.get(cat, []))

    if areas:
        for area in areas:
            for role in AREA_TO_ROLES.get(area, []):
                pool.extend(by_role.get(role, []))

    if not pool:
        return _fallback_hr_questions(count)

    seen = set()
    unique: list[dict] = []
    for item in pool:
        q = item.get("question", "")
        if not q or q in seen:
            continue

        # Intentar traducir la pregunta
        translated = _translate_hr_question(q)
        
        # Si la pregunta no se tradujo (sigue igual) y está en inglés, la descartamos
        if translated == q and is_english_text(q):
            continue

        seen.add(q)
        # Copiar y guardar la versión traducida al español
        item_copy = item.copy()
        item_copy["question"] = translated
        unique.append(item_copy)

    if not unique:
        return _fallback_hr_questions(count)

    selected = random.sample(unique, min(count, len(unique)))
    return [
        {
            "question": item.get("question", ""),
            "category": item.get("category", ""),
            "category_es": HR_CATEGORY_LABELS_ES.get(item.get("category", ""), ""),
            "source_type": item.get("source_type", "Behavioral"),
            "type": "hr",
        }
        for item in selected
    ]


def _fallback_hr_questions(count: int) -> list[dict]:
    fallback = [
        {
            "question": "Cuéntame sobre una ocasión en la que tuviste que adaptarte "
            "rápidamente a un cambio importante en el trabajo.",
            "category": "Adaptability",
            "category_es": "Adaptabilidad",
            "type": "hr",
        },
        {
            "question": "¿Cómo manejas el estrés y los plazos ajustados en proyectos complejos?",
            "category": "Work Style",
            "category_es": "Estilo de trabajo",
            "type": "hr",
        },
        {
            "question": "Describe una situación en la que trabajaste en equipo "
            "para resolver un problema difícil.",
            "category": "Team Collaboration",
            "category_es": "Trabajo en equipo",
            "type": "hr",
        },
        {
            "question": "¿Qué te motiva a seguir creciendo profesionalmente?",
            "category": "Motivation",
            "category_es": "Motivación",
            "type": "hr",
        },
        {
            "question": "Cuéntame sobre un conflicto laboral que hayas resuelto de forma constructiva.",
            "category": "Conflict Resolution",
            "category_es": "Resolución de conflictos",
            "type": "hr",
        },
    ]
    return random.sample(fallback, min(count, len(fallback)))


def detect_areas_from_profile(profile: dict) -> list[str]:
    """Detecta áreas de enfoque a partir del perfil del CV."""
    titulo = str(profile.get("titulo", "")).lower()
    resumen = str(profile.get("resumen", "")).lower()
    experiencia = str(profile.get("experiencia", "")).lower()

    text_parts = [
        titulo,
        resumen,
        experiencia,
        " ".join(profile.get("stack_tecnologico", []) or []),
        " ".join(profile.get("backend", []) or []),
        " ".join(profile.get("frontend", []) or []),
        " ".join(profile.get("bases_datos", []) or []),
    ]
    text = " ".join(text_parts).lower()

    # Identificar si es un perfil de datos (Data Engineer, Data Scientist, BI, ETL, etc.)
    # Esto evita clasificarlo erróneamente como frontend/backend tradicional por palabras clave genéricas
    is_data_profile = any(
        kw in titulo or kw in resumen 
        for kw in ["data", "datos", "analytics", "bi", "ciencia de datos", "machine learning", "etl", "airflow"]
    )

    if is_data_profile:
        detected = ["ciencia_datos", "bases_datos"]
        # Solo agregar backend/frontend si explícitamente se menciona en su título profesional
        if "backend" in titulo:
            detected.append("backend")
        if "frontend" in titulo:
            detected.append("frontend")
        if "fullstack" in titulo or "full-stack" in titulo:
            detected.append("fullstack")
        return detected

    area_keywords = {
        "frontend": [
            "frontend", "front-end", "react", "vue", "angular", "css", "html",
            "javascript", "typescript", "ui", "ux", "diseño web",
        ],
        "backend": [
            "backend", "back-end", "api", "microservicio", "flask", "django",
            "fastapi", "spring", "node", "servidor", "rest",
        ],
        "ciencia_datos": [
            "data", "datos", "machine learning", "ml", "pandas", "numpy",
            "scikit", "analista", "científico", "estadística", "bi",
        ],
        "bases_datos": [
            "sql", "mysql", "postgresql", "mongodb", "redis", "oracle",
            "base de datos", "database", "dba",
        ],
    }

    detected = []
    for area, keywords in area_keywords.items():
        if any(kw in text for kw in keywords):
            detected.append(area)

    if len(detected) >= 2 and "fullstack" not in detected:
        if "frontend" in detected and "backend" in detected:
            detected.append("fullstack")

    if not detected:
        detected = ["fullstack"]

    return detected


def get_tech_focus_for_areas(areas: list[str]) -> list[str]:
    focus: list[str] = []
    for area in areas:
        focus.extend(AREA_TECH_FOCUS.get(area, []))
    return list(dict.fromkeys(focus))
