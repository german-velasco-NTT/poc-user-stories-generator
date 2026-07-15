from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse

from .config import settings
from .models import TaskCreateResponse, TaskResponse, TaskStatus
from .task_service import create_task_from_upload
from .task_store import task_store

REPO_ROOT = Path(__file__).resolve().parents[2]

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/tasks", response_model=TaskCreateResponse)
async def create_task(file: UploadFile = File(...)) -> TaskCreateResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Debe enviar un archivo")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="El archivo está vacío")

    if len(content) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"El archivo supera el límite de {settings.max_upload_bytes // (1024 * 1024)} MB",
        )

    task = create_task_from_upload(REPO_ROOT, file, content)
    return TaskCreateResponse(task_id=task.task_id)


@app.get("/api/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: str) -> TaskResponse:
    task = task_store.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    return task.to_response()


@app.get("/api/tasks/{task_id}/download")
def download_task_result(task_id: str) -> PlainTextResponse:
    task = task_store.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")

    if task.status != TaskStatus.COMPLETED or not task.result_markdown:
        raise HTTPException(status_code=409, detail="La tarea aún no tiene resultado disponible")

    stem = Path(task.filename).stem
    headers = {"Content-Disposition": f'attachment; filename="{stem}-user-stories.md"'}
    return PlainTextResponse(task.result_markdown, media_type="text/markdown; charset=utf-8", headers=headers)
