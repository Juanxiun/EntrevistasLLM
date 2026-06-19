from PIL import Image


def extract_text_from_image(image_path: str) -> str:
    """Extrae texto de una imagen usando pytesseract.

    Nota: requiere que Tesseract y la librería pytesseract estén instalados.
    """

    try:
        import pytesseract
    except ImportError:
        raise RuntimeError(
            "pytesseract no está instalado. Instala pytesseract para leer imágenes: pip install pytesseract"
        )

    img = Image.open(image_path)
    text = pytesseract.image_to_string(img)
    return text
