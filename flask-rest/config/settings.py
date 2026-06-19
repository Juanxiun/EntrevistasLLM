import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()

class Config:

    BASE_DIR = Path(__file__).resolve().parent.parent
    PORT = int(os.getenv("PORT", "5001"))

    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")

    LLAMA_URL = os.getenv("LLAMA_URL", OLLAMA_URL)
    
    # Modelo unificado para evitar swapping en GPUs con baja VRAM (e.g. 4GB)
    DEFAULT_MODEL = os.getenv("LLM_MODEL", "llama3")
    LLAMA_MODEL = os.getenv("LLAMA_MODEL", DEFAULT_MODEL)

    MISTRAL_URL = os.getenv("MISTRAL_URL", OLLAMA_URL)
    MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", DEFAULT_MODEL)

    LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "300"))
    LLM_NUM_PREDICT = int(os.getenv("LLM_NUM_PREDICT", "512"))
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    CV_MAX_CHARS = int(os.getenv("CV_MAX_CHARS", "6000"))
    CV_MAX_PAGES = int(os.getenv("CV_MAX_PAGES", "4"))
    INTERVIEW_QUESTIONS_COUNT = int(os.getenv("INTERVIEW_QUESTIONS_COUNT", "8"))

    PROMPTS_DIR = BASE_DIR / "prompts"
    UPLOAD_FOLDER = str(BASE_DIR / "storage" / "uploads")
    REPORT_FOLDER = str(BASE_DIR / "storage" / "reports")

    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "S@ndia1234")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "entrevistas")

    @classmethod
    def database_url(cls, include_database: bool = True) -> str:
        user = quote_plus(cls.MYSQL_USER)
        password = quote_plus(cls.MYSQL_PASSWORD)
        base = f"mysql+pymysql://{user}:{password}@{cls.MYSQL_HOST}:{cls.MYSQL_PORT}"
        if include_database:
            return f"{base}/{cls.MYSQL_DATABASE}?charset=utf8mb4"
        return f"{base}/?charset=utf8mb4"
