# POC User Stories Generator

Aplicación de prueba que recibe un documento de requisitos, ejecuta el skill `user-stories-generation` mediante **Cursor CLI headless** y devuelve historias de usuario con criterios de aceptación en Markdown.

## Arquitectura

```text
Angular (4200)  -->  FastAPI (8000)  -->  Cursor CLI local  -->  Markdown
```

- **Frontend:** Angular 19 standalone, upload, polling cada 3s, preview markdown y descarga.
- **Backend:** FastAPI, extracción de texto (txt/md/docx/pdf), tareas en memoria.
- **Skill:** `.cursor/skills/requirements/user-stories-generation/SKILL.md` (copiado de IBIOL).

## Requisitos

- Node.js 20+
- Python 3.12+
- [Cursor CLI](https://cursor.com/docs/cli/headless) instalado (`agent` en PATH)
- Variable `CURSOR_API_KEY` configurada

## Desarrollo local

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item ..\.env.example .env
# Editar .env con CURSOR_API_KEY
uvicorn app.main:app --reload --port 8000
```

### Frontend

```powershell
cd frontend
npm install
npm install marked
npm start
```

Abrir http://localhost:4200

## Docker Compose

```powershell
Copy-Item .env.example .env
# Completar CURSOR_API_KEY
docker compose up --build
```

- Frontend: http://localhost:8080
- API: http://localhost:8000

> **Nota:** la imagen del backend no incluye Cursor CLI. Para ejecutar tareas reales con IA en Docker, monte el binario del CLI o ejecute el backend en local.

## API

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/tasks` | Sube documento (`multipart/form-data`, campo `file`) |
| GET | `/api/tasks/{id}` | Consulta estado y resultado |
| GET | `/api/tasks/{id}/download` | Descarga markdown generado |
| GET | `/health` | Health check |

## Límites

- Tamaño máximo de archivo: **10 MB**
- Timeout de tarea: **15 minutos**
- Persistencia: en memoria (se pierde al reiniciar el API)

## Formato de salida

El agente sigue el skill `user-stories-generation` y responde en **español** con historias `US-[ID]`, secciones Como/Quiero/Para y criterios de aceptación.
