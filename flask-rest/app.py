from flask import Flask
from flask_cors import CORS
from werkzeug.serving import WSGIRequestHandler

from database.db import init_database
from routes.cvRoutes import cv_bp
from routes.interviewRoutes import interview_bp

# Configurar timeout del servidor de desarrollo a 300 segundos
WSGIRequestHandler.timeout = 300

app = Flask(__name__)
CORS(app)

app.register_blueprint(cv_bp)
app.register_blueprint(interview_bp)


def preload_models():
    """Pre-carga los modelos en memoria de Ollama al arrancar para evitar lag del primer uso."""
    import requests
    from config.settings import Config

    # Obtener URLs y modelos configurados
    llama_url = Config.LLAMA_URL.rstrip("/") + "/api/generate"
    mistral_url = Config.MISTRAL_URL.rstrip("/") + "/api/generate"

    # Registrar solo modelos únicos para evitar solicitudes redundantes si se usa el mismo modelo.
    models_info = {}
    models_info[Config.LLAMA_MODEL] = llama_url
    models_info[Config.MISTRAL_MODEL] = mistral_url

    for model, url in models_info.items():
        print(f"[INFO] Pre-cargando modelo '{model}' en Ollama ({url})...")
        try:
            # Enviar petición con prompt vacío para cargar el modelo en Ollama.
            # keep_alive = -1 mantiene el modelo en memoria indefinidamente en Ollama.
            resp = requests.post(
                url,
                json={"model": model, "prompt": "", "keep_alive": -1},
                timeout=45,
            )
            if resp.status_code == 200:
                print(f"[SUCCESS] Modelo '{model}' pre-cargado correctamente en Ollama.")
            else:
                print(f"[WARN] No se pudo pre-cargar '{model}' en Ollama: código {resp.status_code}.")
        except Exception as exc:
            print(f"[WARN] Error al pre-cargar modelo '{model}': {exc}. Asegúrate de que Ollama esté activo.")


import os

if not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
    try:
        init_database()
    except Exception as exc:
        print(f"[WARN] No se pudo inicializar MySQL: {exc}")

    # Inicializar dataset (Fine Tuning) y pre-cargar modelos de IA al arrancar
    from services.hrDatasetService import init_dataset_service
    try:
        init_dataset_service()
    except Exception as exc:
        print(f"[WARN] No se pudo inicializar el servicio de dataset: {exc}")

    try:
        preload_models()
    except Exception as exc:
        print(f"[WARN] No se pudo ejecutar la pre-carga de modelos: {exc}")

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=True,
        threaded=True,
    )

