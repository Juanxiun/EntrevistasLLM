import logging

import fitz
from PIL import Image

from config.settings import Config
from utils.cvText import clean_cv_text

logger = logging.getLogger(__name__)

MIN_TEXT_CHARS = 80


def _ocr_page(page: fitz.Page) -> str:
    """Renderiza la página como imagen y aplica OCR."""
    try:
        import pytesseract
    except ImportError:
        return ""

    try:
        matrix = fitz.Matrix(2.0, 2.0)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        return pytesseract.image_to_string(img, lang="spa+eng")
    except Exception as exc:
        logger.debug("OCR falló en página: %s", exc)
        return ""


def _extract_page_text(page: fitz.Page) -> str:
    """Extrae texto usando múltiples estrategias para CVs con diseño."""
    methods: list[str] = []

    try:
        text = page.get_text("text", sort=True)
        if text and text.strip():
            methods.append(text.strip())
    except Exception:
        pass

    try:
        blocks = page.get_text("blocks", sort=True)
        block_text = []
        for block in blocks:
            if isinstance(block, (list, tuple)) and len(block) >= 5:
                content = block[4]
                if isinstance(content, str) and content.strip():
                    block_text.append(content.strip())
        if block_text:
            methods.append("\n".join(block_text))
    except Exception:
        pass

    try:
        words = page.get_text("words", sort=True)
        if words:
            word_text = " ".join(w[4] for w in words if len(w) >= 5 and w[4].strip())
            if word_text.strip():
                methods.append(word_text.strip())
    except Exception:
        pass

    best = max(methods, key=len, default="")
    if len(best) < MIN_TEXT_CHARS:
        ocr_text = _ocr_page(page)
        if len(ocr_text.strip()) > len(best.strip()):
            best = ocr_text

    return best


def extract_text(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    parts: list[str] = []
    max_pages = Config.CV_MAX_PAGES
    try:
        for i, page in enumerate(doc):
            if i >= max_pages:
                break
            page_text = _extract_page_text(page)
            if page_text.strip():
                parts.append(page_text)
    finally:
        doc.close()

    combined = clean_cv_text("\n\n".join(parts))

    if len(combined.strip()) < MIN_TEXT_CHARS:
        combined = _ocr_full_document(pdf_path, max_pages)

    return clean_cv_text(combined)


def _ocr_full_document(pdf_path: str, max_pages: int) -> str:
    """OCR completo como último recurso para PDFs escaneados o con diseño gráfico."""
    doc = fitz.open(pdf_path)
    parts: list[str] = []
    try:
        for i, page in enumerate(doc):
            if i >= max_pages:
                break
            ocr_text = _ocr_page(page)
            if ocr_text.strip():
                parts.append(ocr_text.strip())
    finally:
        doc.close()
    return "\n\n".join(parts)
