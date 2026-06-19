import json
import os
from pathlib import Path

from config.settings import Config
from services.llmClient import LlmClient
from services.promptBuilder import build_interview_prompt


class MistralService:

    @staticmethod
    def _mistral_endpoint():
        return os.getenv("MISTRAL_URL") or Config.MISTRAL_URL

    @staticmethod
    def _load_prompt(filename: str) -> str:
        prompt_path = Path(Config.PROMPTS_DIR) / filename
        if prompt_path.exists():
            return prompt_path.read_text(encoding="utf-8")
        return ""

    @staticmethod
    def _compact_profile(candidate_data) -> str:
        if isinstance(candidate_data, str):
            return candidate_data[:2000]
        if isinstance(candidate_data, dict):
            compact = {
                k: v for k, v in candidate_data.items()
                if v not in (None, "", [], {})
            }
            return json.dumps(compact, ensure_ascii=False)
        return str(candidate_data or "")

    @staticmethod
    def generate_questions(
        candidate_data,
        calibration_areas=None,
        calibration_mode=None,
    ):
        count = Config.INTERVIEW_QUESTIONS_COUNT

        if calibration_areas is not None or calibration_mode:
            prompt = build_interview_prompt(
                candidate_data,
                calibration_areas=calibration_areas,
                calibration_mode=calibration_mode,
            )
        else:
            prompt_template = MistralService._load_prompt("interviewPrompt.txt")
            if not prompt_template:
                prompt_template = (
                    "Genera {question_count} preguntas técnicas en JSON "
                    '[{{"id":1,"question":"..."}}] para:\n{candidate_data}'
                )
            candidate_data_str = MistralService._compact_profile(candidate_data)
            prompt = (
                prompt_template
                .replace("{candidate_data}", candidate_data_str)
                .replace("{question_count}", str(count))
            )

        result = LlmClient.generate(
            MistralService._mistral_endpoint(),
            Config.MISTRAL_MODEL,
            prompt,
            num_predict=1200,
        )

        if isinstance(result, dict) and "questions" in result:
            return result["questions"]
        return result


def generate_custom(prompt):
    return LlmClient.generate(
        MistralService._mistral_endpoint(),
        Config.MISTRAL_MODEL,
        prompt,
        num_predict=700,
    )
