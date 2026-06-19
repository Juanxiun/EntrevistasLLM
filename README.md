\# Sistema de Gestión de Entrevistas (TM-proy)

Este proyecto es una plataforma automatizada para la gestión y evaluación de entrevistas mediante modelos de lenguaje (LLMs). Consta de dos componentes principales comunicados de forma transparente:

*   **Backend:** API construida con **Python / Flask** encargada del procesamiento de CVs, orquestación de prompts con Ollama y persistencia de datos en MySQL.
*   **Frontend:** Aplicación web reactiva e interactiva desarrollada con **Deno / Fresh**.

\--- ## 🛠️ Requisitos Previos Antes de comenzar, asegúrate de tener instalado:

*   [Python 3.10+](https://www.python.org/downloads/)
*   [Deno (Última versión estable)](https://deno.land/#installation)
*   [Ollama](https://ollama.com/) (Con el modelo `llama3` descargado localmente)
*   Servidor **MySQL** activo.

\--- ## 🚀 Configuración del Backend (flask-rest) El backend expone sus servicios en el puerto `5001`. ### 1. Variables de Entorno (.env) Crea un archivo llamado `.env` dentro de la carpeta `flask-rest/` y define los parámetros del sistema, los modelos de IA y tus credenciales de MySQL:

PORT=5001

# Configuración del LLM (Ollama)
OLLAMA\_URL=http://127.0.0.1:11434
LLM\_MODEL=llama3
LLM\_TIMEOUT=300
LLM\_TEMPERATURE=0.1

# Configuración de Base de Datos (MySQL)
MYSQL\_HOST=127.0.0.1
MYSQL\_PORT=3306
MYSQL\_USER=root
MYSQL\_PASSWORD=TuPasswordAqui
MYSQL\_DATABASE=entrevistas

# Parámetros del Negocio
CV\_MAX\_CHARS=6000
CV\_MAX\_PAGES=4
INTERVIEW\_QUESTIONS\_COUNT=8

\### 2. Entorno Virtual y Dependencias Desde la terminal, navega a la carpeta del backend y ejecuta los siguientes comandos: **En Windows (PowerShell):**

cd flask-rest
python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt

**En Linux / macOS:**

cd flask-rest
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

\### 3. Inicializar la Base de Datos Asegúrate de que tu servicio MySQL esté corriendo y que los datos del `.env` sean correctos. Luego ejecuta el script para estructurar las tablas:

python init\_db.py

\### 4. Lanzar el Servidor Inicia la API de Flask:

python app.py

\--- ## 🌐 Configuración del Frontend (frontend) El frontend se encarga de la interfaz de usuario y delega las peticiones del negocio al backend. ### 1. Instalación de Deno (Si no lo tienes)

Plataforma

Comando de Instalación

**Windows (Winget)**

`winget install Denoland.Deno`

**Windows (PowerShell)**

`irm https://deno.land/install.ps1 | iex`

**macOS / Linux**

`curl -fsSL https://deno.land/x/install/install.sh | sh`

\### 2. Ejecutar en Modo Desarrollo Navega a la carpeta del frontend. Deno se encargará de resolver y cachear los paquetes automáticamente la primera vez que inicies el servidor.

cd frontend
deno task start

> **Nota de Proxying:** El proyecto incluye el script `flaskProxy.ts`. Toda petición dirigida hacia las rutas `/api/*` en el frontend será redirigida automáticamente hacia `http://localhost:5001`.

\--- ## 📁 Estructura General del Espacio de Trabajo

TM-proy/
├── flask-rest/               # API Backend (Flask)
│   ├── config/               # Configuraciones del sistema (settings.py)
│   ├── database/             # Mapeo y conexión (db.py, models.py)
│   ├── storage/              # Repositorio local de archivos (Subidas y Reportes)
│   ├── utils/                # Lectores de PDF y herramientas de FineTuning
│   ├── .env                  # Variables sensibles del entorno (Ignorado en Git)
│   └── app.py                # Entrada principal del Backend
└── frontend/                 # Aplicación Cliente (Deno + Fresh)
    ├── islands/              # Componentes interactivos e hidratados en el cliente
    ├── routes/               # Manejador de rutas estáticas y dinámicas
    └── deno.json             # Manifiesto de tareas y dependencias de Deno
