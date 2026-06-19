# CV Interview API (Flask)

API en Python/Flask para procesar CVs (PDF/imagen), extraer datos con Llama3 local y generar/evaluar entrevistas con Mistral local.

Requisitos mínimos:

- Python 3.10+
- Tesseract OCR instalado (para extraer texto de imágenes)

Instalación:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Variables de entorno opcionales:

- `OLLAMA_URL` - URL del servidor Ollama local (por defecto `http://localhost:11434`)
- `LLAMA_URL` - URL del servidor para Llama, por defecto toma `OLLAMA_URL` si no se define.
- `MISTRAL_URL` - URL del servidor para Mistral, por defecto toma `OLLAMA_URL` si no se define.
- `LLAMA_MODEL` - nombre del modelo Llama3 local en Ollama (por defecto `llama3`)
- `MISTRAL_MODEL` - nombre del modelo Mistral local en Ollama (por defecto `mistral`)

El texto de los prompts se carga desde `prompts/cvPrompt.txt`, `prompts/interviewPrompt.txt` y `prompts/evaluationPrompt.txt`.

Ejecutar la API (Puerto 5001):

```bash
python app.py
```

Endpoints:

- `POST /api/cv/upload` - subir archivo `multipart/form-data` con campo `file`. Devuelve `candidate_profile` (JSON) extraído por Llama3.
- `POST /api/interview/generate` - enviar perfil JSON para generar preguntas (Mistral).
- `POST /api/interview/evaluate` - enviar `{ profile, answers }` para evaluación final (Mistral).

Notas sobre los modelos locales:

La API asume que ambos modelos están expuestos como servicios HTTP que aceptan `POST /api/generate` con JSON `{ model, prompt, stream }` y devuelven JSON con la clave `response`. Ajusta los servidores locales (por ejemplo Ollama, HTTP wrappers para Llama.cpp o Mistral local) para esa interfaz.
