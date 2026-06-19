import re

from config.settings import Config


def clean_cv_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()
    max_chars = Config.CV_MAX_CHARS
    if len(text) > max_chars:
        text = text[:max_chars]
    return text
