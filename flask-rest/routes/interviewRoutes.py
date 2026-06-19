import json
import re

from flask import Blueprint, jsonify, request, send_file

from services.interviewDbService import InterviewDbService
from services.interviewService import InterviewService
from services.mistralService import MistralService
from services.pdfExportService import PdfExportService

interview_bp = Blueprint(
    "interview",
    __name__,
    url_prefix="/api/interview",
)


def _parse_json_field(value, default=None):
    if value is None:
        return default
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except Exception:
        return value


def _parse_profile_from_request():
    if request.content_type and "multipart/form-data" in request.content_type:
        profile = _parse_json_field(request.form.get("profile"))
        if isinstance(profile, dict) and profile:
            return profile

        profile = {}
        if request.form.get("name"):
            profile["nombre"] = request.form.get("name")
        if request.form.get("experience"):
            profile["experiencia"] = request.form.get("experience")
            profile["años_experiencia"] = request.form.get("experience")
        if request.form.get("skills"):
            skills = request.form.get("skills", "")
            profile["stack_tecnologico"] = [s.strip() for s in skills.split(",") if s.strip()]

        for key in request.form:
            if key not in ("profile", "name", "experience", "skills", "questions", "answers", "cv_filename", "calibration_areas", "calibration_mode"):
                if not re.match(r"^q\d+$", key):
                    profile[key] = request.form.get(key)

        if profile:
            return profile

    data = request.get_json(silent=True)
    if isinstance(data, dict):
        if "profile" in data:
            return data.get("profile") or {}
        return data
    return {}


def _parse_answers_from_request():
    answers = {}

    if request.content_type and "multipart/form-data" in request.content_type:
        parsed = _parse_json_field(request.form.get("answers"), {})
        if isinstance(parsed, dict):
            answers.update(parsed)

        for key in request.form:
            match = re.match(r"^q(\d+)$", key)
            if match:
                value = request.form.get(key, "").strip()
                if value:
                    answers[match.group(1)] = value
    else:
        data = request.get_json(silent=True) or {}
        parsed = data.get("answers", {})
        if isinstance(parsed, dict):
            answers.update(parsed)

    return answers


def _parse_questions_from_request():
    if request.content_type and "multipart/form-data" in request.content_type:
        questions = _parse_json_field(request.form.get("questions"), [])
    else:
        data = request.get_json(silent=True) or {}
        questions = data.get("questions", [])

    if isinstance(questions, dict) and "questions" in questions:
        questions = questions["questions"]
    return questions if isinstance(questions, list) else []


def _parse_calibration_from_request():
    areas = []
    mode = "areas"

    if request.content_type and "multipart/form-data" in request.content_type:
        raw_areas = request.form.get("calibration_areas")
        if raw_areas:
            parsed = _parse_json_field(raw_areas, [])
            if isinstance(parsed, list):
                areas = parsed
            elif isinstance(parsed, str):
                areas = [a.strip() for a in parsed.split(",") if a.strip()]
        if request.form.get("calibration_mode"):
            mode = request.form.get("calibration_mode", "areas")
    else:
        data = request.get_json(silent=True) or {}
        raw_areas = data.get("calibration_areas", [])
        if isinstance(raw_areas, list):
            areas = raw_areas
        elif isinstance(raw_areas, str):
            areas = [a.strip() for a in raw_areas.split(",") if a.strip()]
        mode = data.get("calibration_mode", "areas")

    return areas, mode


@interview_bp.route("/generate", methods=["POST"])
def generate_questions():
    profile = _parse_profile_from_request()
    calibration_areas, calibration_mode = _parse_calibration_from_request()
    questions = MistralService.generate_questions(
        profile,
        calibration_areas=calibration_areas,
        calibration_mode=calibration_mode,
    )

    if isinstance(questions, dict) and "questions" in questions:
        questions = questions["questions"]
    if isinstance(questions, str):
        questions = _parse_json_field(questions, [])

    return jsonify({"questions": questions})


@interview_bp.route("/evaluate", methods=["POST"])
def evaluate():
    profile = _parse_profile_from_request()
    answers = _parse_answers_from_request()
    questions = _parse_questions_from_request()

    if request.content_type and "multipart/form-data" in request.content_type:
        cv_filename = request.form.get("cv_filename")
    else:
        data = request.get_json(silent=True) or {}
        cv_filename = data.get("cv_filename")

    calibration_areas, calibration_mode = _parse_calibration_from_request()
    result = InterviewService.evaluate(
        profile,
        answers,
        calibration_areas=calibration_areas,
        calibration_mode=calibration_mode,
    )

    if isinstance(result, str):
        result = _parse_json_field(result, {})

    saved = InterviewDbService.save_interview(
        candidate_profile=profile,
        questions=questions,
        answers=answers,
        evaluation=result,
        cv_filename=cv_filename,
    )

    return jsonify({
        "evaluation": result,
        "interview_id": saved.get("id"),
        "saved": saved,
    })


@interview_bp.route("/list", methods=["GET"])
def list_interviews():
    return jsonify({"interviews": InterviewDbService.list_interviews()})


@interview_bp.route("/<int:interview_id>", methods=["GET"])
def get_interview(interview_id):
    interview = InterviewDbService.get_interview(interview_id)
    if not interview:
        return jsonify({"error": "Entrevista no encontrada"}), 404
    return jsonify(interview)


@interview_bp.route("/<int:interview_id>/export", methods=["GET"])
def export_interview(interview_id):
    interview = InterviewDbService.get_interview(interview_id)
    if not interview:
        return jsonify({"error": "Entrevista no encontrada"}), 404

    pdf_buffer = PdfExportService.generate_feedback_pdf(interview)
    nombre = (interview.get("nombre") or "candidato").replace(" ", "_")
    filename = f"entrevista_{nombre}_{interview_id}.pdf"

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )
