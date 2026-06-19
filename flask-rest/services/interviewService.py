import json
from pathlib import Path

from config.settings import Config
from services.evaluationValidator import normalize_evaluation
from services.mistralService import generate_custom
from services.promptBuilder import build_evaluation_prompt, normalize_calibration


class InterviewService:

    @staticmethod
    def _load_prompt(filename: str) -> str:
        prompt_path = Path(Config.PROMPTS_DIR) / filename
        if prompt_path.exists():
            return prompt_path.read_text(encoding="utf-8")
        return ""

    @staticmethod
    def evaluate(
        candidate_profile,
        answers,
        calibration_areas=None,
        calibration_mode=None,
    ):
        if isinstance(candidate_profile, (dict, list)):
            candidate_profile_str = json.dumps(
                candidate_profile, ensure_ascii=False, indent=2
            )
            profile_dict = candidate_profile if isinstance(candidate_profile, dict) else {}
        else:
            candidate_profile_str = str(candidate_profile or "")
            try:
                profile_dict = json.loads(candidate_profile_str) if candidate_profile_str else {}
            except Exception:
                profile_dict = {}

        if isinstance(answers, (dict, list)):
            answers_str = json.dumps(answers, ensure_ascii=False, indent=2)
        else:
            answers_str = str(answers or "")

        # Normalizar calibración de áreas para usar en la normalización de la evaluación
        areas, mode = normalize_calibration(calibration_areas, calibration_mode, profile_dict)

        if calibration_areas is not None or calibration_mode:
            prompt = build_evaluation_prompt(
                candidate_profile_str,
                answers_str,
                calibration_areas=calibration_areas,
                calibration_mode=calibration_mode,
            )
        else:
            prompt_template = InterviewService._load_prompt("evaluationPrompt.txt")
            if not prompt_template:
                prompt_template = """
                    Eres un evaluador de entrevistas técnicas.

                    Perfil:
                    {candidate_profile}

                    Respuestas:
                    {answers}

                    Genera solo un JSON válido con esta estructura:
                        {
                          "score_general": 0,
                          "score_backend": 0,
                          "score_frontend": 0,
                          "score_bases_datos": 0,
                          "score_api_rest": 0,
                          "score_python": 0,
                          "porcentaje_domino": 0,
                          "areas_dominio": ["..."],
                          "areas_mejorar": ["..."],
                          "fortalezas": ["..."],
                          "debilidades": ["..."],
                          "recomendaciones": ["..."],
                          "veredicto": "APTO"
                        }

                    Responde solo con el JSON, sin texto adicional. El contenido debe estar en español.
                """
            prompt = prompt_template.replace("{candidate_profile}", candidate_profile_str)
            prompt = prompt.replace("{answers}", answers_str)

        raw = generate_custom(prompt)
        return normalize_evaluation(raw if isinstance(raw, dict) else {}, areas=areas, profile=profile_dict)
