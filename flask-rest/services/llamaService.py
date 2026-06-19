import os
from pathlib import Path

from config.settings import Config
from services.llmClient import LlmClient


class LlamaService:

    @staticmethod
    def _llama_endpoint():
        return os.getenv("LLAMA_URL") or Config.LLAMA_URL

    @staticmethod
    def _load_prompt(filename: str) -> str:
        prompt_path = Path(Config.PROMPTS_DIR) / filename
        if prompt_path.exists():
            return prompt_path.read_text(encoding="utf-8")
        return ""

    @staticmethod
    def analyze_cv(cv_text: str) -> dict:
        prompt_template = LlamaService._load_prompt("cvPrompt.txt")
        if not prompt_template:
            prompt_template = (
                "Analiza este CV y responde SOLO JSON con nombre, titulo, experiencia, "
                "stack_tecnologico, backend, frontend, bases_datos, resumen.\n\nCV:\n{cv_text}"
            )

        prompt = prompt_template.replace("{cv_text}", cv_text)
        return LlmClient.generate(
            LlamaService._llama_endpoint(),
            Config.LLAMA_MODEL,
            prompt,
            num_predict=700,
        )
