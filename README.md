¡Excelente! Tienes un stack genial: un frontend moderno con **Deno / Fresh** y un backend robusto de Inteligencia Artificial/Procesamiento con **Python / Flask**.

Aquí tienes el archivo `.gitignore` unificado para la raíz (`TM-proy/`) y el archivo `README.md` global detallado paso a paso para que cualquiera (o tú mismo en el futuro) pueda levantar el proyecto sin fricciones.

1\. Archivo `.gitignore` Global
-------------------------------

Crea un archivo llamado `.gitignore` en la raíz de la carpeta `TM-proy/`. Este archivo evitará que subas entornos virtuales, archivos temporales de Python, datos cargados por usuarios (los PDFs de ejemplo) o configuraciones locales.

Fragmento de código

    # ==========================================
    # GITIGNORE GLOBAL (Frontend & Backend)
    # ==========================================
    
    # --- Python / Flask (Backend) ---
    __pycache__/
    *.py[cod]
    *$py.class
    *.elc
    .Python
    env/
    venv/
    ENV/
    env.bak/
    venv.bak/
    .env
    .venv
    
    # Archivos de la base de datos local
    *.db
    *.sqlite3
    
    # Evitar subir archivos pesados / subidos por usuarios o reportes generados
    **/storage/uploads/*.pdf
    **/storage/reports/*
    !**/storage/reports/.gitkeep
    
    # Evitar subir caches de datasets si se regeneran de forma dinámica
    **/utils/fineTuning/hr_questions_cache.json
    
    # --- Deno / Fresh / Vite (Frontend) ---
    .deno/
    node_modules/
    npm/
    .env.local
    .env.development.local
    .env.test.local
    .env.production.local
    
    # Logs
    logs
    *.log
    npm-debug.log*
    yarn-debug.log*
    yarn-error.log*
    pnpm-debug.log*
    
    # Mac/Windows archivos del sistema
    .DS_Store
    Thumbs.db

2\. Archivo `README.md` Global
------------------------------

Crea un archivo llamado `README.md` en la raíz de `TM-proy/`. Está estructurado para explicar cómo configurar tanto el entorno de Python como el de Deno desde cero.

Markdown

    # Sistema de Gestión de Entrevistas (TM-proy)
    
    Este proyecto consta de dos partes principales:
    1. **Backend**: API en Python utilizando Flask para el procesamiento de CVs, prompts de IA y manejo de datos.
    2. **Frontend**: Aplicación web moderna construida con Deno y el framework Fresh.
    
    ---
    
    ## 🛠️ Requisitos Previos
    
    Asegúrate de tener instalado en tu sistema:
    * **Python**: Versión 3.10 o superior.
    * **Deno**: Última versión estable.
    
    ---
    
    ## 🚀 Configuración del Backend (Flask)
    
    El backend corre en el puerto `5001` (configurado para no entrar en conflicto con el puerto por defecto de MacOS o Deno).
    
    ### 1. Crear y activar el entorno virtual
    Dirígete a la carpeta del backend e inicia un entorno virtual (`venv`):
    
    **En Windows (PowerShell):**
    ```bash
    python -m venv venv
    .\venv\Scripts\Activate.ps1

**En Linux / macOS:**

Bash

    python3 -m venv venv
    source venv/bin/activate

### 2\. Instalar dependencias

Con el entorno virtual activo, instala los paquetes necesarios:

Bash

    pip install -r requirements.txt

### 3\. Inicializar la Base de Datos

Antes de correr la app por primera vez, ejecuta el script de inicialización:

Bash

    python init_db.py

### 4\. Ejecutar la aplicación

Para levantar el servidor Flask en el puerto `5001`:

Bash

    flask run --port=5001
    # O directamente si tu script app.py define el puerto:
    python app.py

🌐 Configuración del Frontend (Deno / Fresh)
--------------------------------------------

El frontend utiliza **Deno**, un entorno seguro para JavaScript y TypeScript que no requiere de `npm install` tradicional para las dependencias base, pero usa Vite para ciertos recursos del cliente.

### 1\. Instalación de Deno (Si no lo tienes)

**Vía Winget (Windows):**

Bash

    winget install Denoland.Deno

**Vía PowerShell (Windows):**

PowerShell

    irm [https://deno.land/install.ps1](https://deno.land/install.ps1) | iex

**Vía Shell (macOS / Linux):**

Bash

    curl -fsSL [https://deno.land/x/install/install.sh](https://deno.land/x/install/install.sh) | sh

**Vía Chocolatey (Windows alternativo):**

Bash

    choco install deno

### 2\. Ejecutar el Frontend en modo desarrollo

Entra a la carpeta del frontend y ejecuta el comando de inicio de Fresh. Deno descargará automáticamente las dependencias declaradas en `deno.json` en su primer inicio.

Bash

    deno task start

_Nota: El frontend incluye un proxy (`flaskProxy.ts`) configurado para redirigir las peticiones de `/api` hacia `http://localhost:5001` de manera automática._

📁 Estructura del Proyecto General
----------------------------------

Plaintext

    TM-proy/
    ├── [Backend Folder]/       # Código Flask (Modelos, Servicios, Prompts)
    │   ├── storage/            # Almacenamiento local de CVs y Reportes (Ignorado en Git)
    │   ├── app.py              # Punto de entrada Flask (Puerto 5001)
    │   └── requirements.txt    # Dependencias de Python
    └── [Frontend Folder]/      # Código Deno / Fresh
        ├── islands/            # Componentes interactivos del cliente (Counters, Wizards)
        ├── routes/             # Rutas y páginas de la aplicación
        └── deno.json           # Configuración y scripts de Deno
---
    
    ### 💡 Un par de consejos antes de hacer el `git push`:
    1. Asegúrate de que los nombres de las carpetas en la sección *Estructura del Proyecto General* del `README.md` coincidan exactamente con cómo llamaste a tus carpetas de Frontend y Backend.
    2. Si tienes variables de entorno secretas (como API keys de Mistral o Llama), crea un archivo `.env.example` en la carpeta del backend con valores vacíos para que el resto sepa qué variables se necesitan sin exponer tus credenciales reales.