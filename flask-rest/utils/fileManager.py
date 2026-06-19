import os
from werkzeug.datastructures import FileStorage
from config.settings import Config


def ensure_dirs():
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(Config.REPORT_FOLDER, exist_ok=True)


def save_upload(file: FileStorage) -> str:
    ensure_dirs()
    filename = file.filename
    path = os.path.join(Config.UPLOAD_FOLDER, filename)
    file.save(path)
    return path
