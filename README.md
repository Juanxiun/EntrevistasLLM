# Sistema de Gestión de Entrevistas (TM-proy)

<p>Este proyecto es una plataforma automatizada para la gestión y evaluación de entrevistas mediante modelos de lenguaje (LLMs). Consta de dos componentes principales comunicados de forma transparente:</p>

<ul>
  <li><strong>Backend:</strong> API construida con <strong>Python / Flask</strong> encargada del procesamiento de CVs, orquestación de prompts con Ollama y persistencia de datos en MySQL.</li>
  <li><strong>Frontend:</strong> Aplicación web reactiva e interactiva desarrollada con <strong>Deno / Fresh</strong>.</li>
</ul>

---

## 🛠️ Requisitos Previos

Antes de comenzar, asegúrate de tener instalado:
<ul>
  <li><a href="https://www.python.org/downloads/">Python 3.10+</a></li>
  <li><a href="https://deno.land/#installation">Deno (Última versión estable)</a></li>
  <li><a href="https://ollama.com/">Ollama</a> (Con el modelo <code>llama3</code> descargado localmente)</li>
  <li>Servidor <strong>MySQL</strong> activo.</li>
</ul>

---

## 🚀 Configuración del Backend (flask-rest)

El backend expone sus servicios en el puerto <code>5001</code>.

### 1. Variables de Entorno (.env)
Crea un archivo llamado <code>.env</code> dentro de la carpeta <code>flask-rest/</code> y define los parámetros del sistema, los modelos de IA y tus credenciales de MySQL:

<pre>
PORT=5001

# Configuración del LLM (Ollama)
OLLAMA_URL=http://127.0.0.1:11434
LLM_MODEL=llama3
LLM_TIMEOUT=300
LLM_TEMPERATURE=0.1

# Configuración de Base de Datos (MySQL)
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=TuPasswordAqui
MYSQL_DATABASE=entrevistas

# Parámetros del Negocio
CV_MAX_CHARS=6000
CV_MAX_PAGES=4
INTERVIEW_QUESTIONS_COUNT=8
</pre>

### 2. Entorno Virtual y Dependencias
Desde la terminal, navega a la carpeta del backend y ejecuta los siguientes comandos:

<strong>En Windows (PowerShell):</strong>
<pre>
cd flask-rest
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
</pre>

<strong>En Linux / macOS:</strong>
<pre>
cd flask-rest
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
</pre>

### 3. Inicializar la Base de Datos
Asegúrate de que tu servicio MySQL esté corriendo y que los datos del <code>.env</code> sean correctos. Luego ejecuta el script para estructurar las tablas:
<pre>
python init_db.py
</pre>

### 4. Lanzar el Servidor
Inicia la API de Flask:
<pre>
python app.py
</pre>

---

## 🌐 Configuración del Frontend (frontend)

El frontend se encarga de la interfaz de usuario y delega las peticiones del negocio al backend.

### 1. Instalación de Deno (Si no lo tienes)

<table border="1" cellpadding="5" cellspacing="0">
  <thead>
    <tr>
      <th>Plataforma</th>
      <th>Comando de Instalación</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Windows (Winget)</strong></td>
      <td><code>winget install Denoland.Deno</code></td>
    </tr>
    <tr>
      <td><strong>Windows (PowerShell)</strong></td>
      <td><code>irm https://deno.land/install.ps1 | iex</code></td>
    </tr>
    <tr>
      <td><strong>macOS / Linux</strong></td>
      <td><code>curl -fsSL https://deno.land/x/install/install.sh | sh</code></td>
    </tr>
  </tbody>
</table>

### 2. Ejecutar en Modo Desarrollo
Navega a la carpeta del frontend. Deno se encargará de resolver y cachear los paquetes automáticamente la primera vez que inicies el servidor.
<pre>
cd frontend
deno task start
</pre>

<blockquote>
  <strong>Nota de Proxying:</strong> El proyecto incluye el script <code>flaskProxy.ts</code>. Toda petición dirigida hacia las rutas <code>/api/*</code> en el frontend será redirigida automáticamente hacia <code>http://localhost:5001</code>.
</blockquote>

---

## 📁 Estructura General del Espacio de Trabajo

<pre>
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
</pre>
