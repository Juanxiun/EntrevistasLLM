from utils.pdfReader import extract_text
import os


def extract_text_from_pdf(pdf_path):
    return extract_text(pdf_path)


def extract_text_from_file(path: str) -> str:
    _, ext = os.path.splitext(path.lower())
    if ext == ".pdf":
        return extract_text(path)
    if ext in [".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"]:
        try:
            from utils.imageReader import extract_text_from_image
        except ImportError:
            return ""

        try:
            return extract_text_from_image(path)
        except RuntimeError:
            return ""
    # fallback: try reading as PDF
    try:
        return extract_text(path)
    except Exception:
        return ""
