import json
import re

from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from models.canditate import CandidateProfile
from services.cvProcessor import extract_text_from_file
from services.llamaService import LlamaService
from services.mistralService import MistralService
from utils.fileManager import save_upload

cv_bp = Blueprint("cv", __name__, url_prefix="/api/cv")


def _normalize_profile(candidate_profile_raw):
    if isinstance(candidate_profile_raw, dict) and "response" in candidate_profile_raw:
        raw_text = candidate_profile_raw["response"]
        if isinstance(raw_text, str):
            match = re.search(r"(\{.*\}|\[.*\])", raw_text, re.S)
            if match:
                try:
                    return json.loads(match.group(1))
                except Exception:
                    return candidate_profile_raw
    return candidate_profile_raw


def _parse_profile(candidate_profile_raw):
    candidate_profile_raw = _normalize_profile(candidate_profile_raw)

    if isinstance(candidate_profile_raw, dict) and candidate_profile_raw.get("error"):
        return None, candidate_profile_raw["error"]

    # Si es una cadena, intentar extraer JSON con regex robusto
    if isinstance(candidate_profile_raw, str):
        try:
            candidate_profile_raw = json.loads(candidate_profile_raw)
        except Exception:
            # Buscar el bloque JSON { ... }
            match = re.search(r"(\{.*\})", candidate_profile_raw, re.S)
            if match:
                try:
                    candidate_profile_raw = json.loads(match.group(1))
                except Exception:
                    pass

    # Si sigue sin ser un diccionario, construir un perfil mínimo de fallback con los textos crudos
    if not isinstance(candidate_profile_raw, dict):
        text_content = str(candidate_profile_raw or "")
        candidate_profile_raw = {
            "nombre": "Candidato",
            "titulo": "Especialista TI",
            "experiencia": text_content[:500],
            "resumen": text_content[:1000],
            "stack_tecnologico": [],
            "backend": [],
            "frontend": [],
            "bases_datos": []
        }

    try:
        return CandidateProfile.parse_obj(candidate_profile_raw).dict(by_alias=True), None
    except Exception:
        # En caso de cualquier otro fallo de validación de campos, devolver el diccionario directamente
        return candidate_profile_raw, None


def _normalize_questions(questions):
    if isinstance(questions, dict) and "questions" in questions:
        questions = questions["questions"]
    if isinstance(questions, str):
        try:
            questions = json.loads(questions)
        except Exception:
            questions = []
    if isinstance(questions, dict) and questions.get("error"):
        return None, questions["error"]
    if not isinstance(questions, list):
        return [], None
    return questions, None


def _process_cv_file():
    if "file" not in request.files:
        return None, ("file required", 400)

    upload = request.files["file"]
    if not upload.filename:
        return None, ("archivo vacío", 400)

    path = save_upload(upload)

    # Extraer texto del PDF — puede ser lento en documentos grandes
    try:
        cv_text = extract_text_from_file(path)
    except Exception as exc:
        return None, (f"Error al leer el PDF: {exc}", 422)

    if not cv_text.strip():
        return None, (
            "No se pudo extraer texto del PDF. Verifica que no sea una imagen escaneada.",
            422,
        )

    # Truncar texto muy largo para no saturar el contexto del LLM.
    # Ollama/LLaMA con contexto de 4k–8k tokens: ~6 000 caracteres es suficiente
    # para capturar todo el perfil relevante de un CV.
    MAX_CV_CHARS = 6_000
    if len(cv_text) > MAX_CV_CHARS:
        cv_text_for_llm = cv_text[:MAX_CV_CHARS]
    else:
        cv_text_for_llm = cv_text

    profile_raw = LlamaService.analyze_cv(cv_text_for_llm)
    profile, profile_error = _parse_profile(profile_raw)
    if profile_error:
        return None, (profile_error, 502)

    return {
        "path": path,
        "filename": upload.filename,
        "cv_text": cv_text,           # texto completo para snippet/stats
        "cv_text_for_llm": cv_text_for_llm,
        "candidate_profile": profile,
    }, None


@cv_bp.route("/upload", methods=["POST"])
def upload_cv():
    data, error = _process_cv_file()
    if error:
        return jsonify({"error": error[0]}), error[1]

    return jsonify({
        "candidate_profile": data["candidate_profile"],
        "cv_text_snippet": data["cv_text"][:500],
        "cv_chars": len(data["cv_text"]),
    })


@cv_bp.route("/start", methods=["POST"])
def start_interview():
    """Sube CV, analiza perfil y genera preguntas en una sola petición."""
    data, error = _process_cv_file()
    if error:
        return jsonify({"error": error[0]}), error[1]

    calibration_areas = []
    calibration_mode = "areas"
    raw_areas = request.form.get("calibration_areas")
    if raw_areas:
        try:
            calibration_areas = json.loads(raw_areas)
        except Exception:
            calibration_areas = [a.strip() for a in raw_areas.split(",") if a.strip()]
    if request.form.get("calibration_mode"):
        calibration_mode = request.form.get("calibration_mode")

    questions_raw = MistralService.generate_questions(
        data["candidate_profile"],
        calibration_areas=calibration_areas,
        calibration_mode=calibration_mode,
    )
    questions, questions_error = _normalize_questions(questions_raw)

    if questions_error:
        return jsonify({"error": questions_error}), 502

    if not questions:
        return jsonify({"error": "No se generaron preguntas. Intenta de nuevo."}), 502

    return jsonify({
        "candidate_profile": data["candidate_profile"],
        "questions": questions,
        "cv_text_snippet": data["cv_text"][:500],
        "cv_chars": len(data["cv_text"]),
        "cv_filename": data["filename"],
    })