from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import UploadFile

from .config import settings
from .cursor_runner import CursorCliError, run_cursor_agent
from .document_extractor import extract_text
from .models import TaskRecord, TaskStatus
from .task_store import run_in_background, task_store


def ensure_runtime_dirs(repo_root: Path) -> tuple[Path, Path]:
    uploads_dir = repo_root / settings.uploads_dir
    workspace_dir = repo_root / settings.workspace_dir
    uploads_dir.mkdir(parents=True, exist_ok=True)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    return uploads_dir, workspace_dir


def create_task_from_upload(
    repo_root: Path,
    upload: UploadFile,
    content: bytes,
) -> TaskRecord:
    uploads_dir, workspace_dir = ensure_runtime_dirs(repo_root)

    task_id = str(uuid.uuid4())
    filename = upload.filename or "documento.txt"
    extracted_text = extract_text(filename, content)

    task_workspace = workspace_dir / task_id
    task_workspace.mkdir(parents=True, exist_ok=True)

    source_path = task_workspace / "source-document.txt"
    source_path.write_text(extracted_text, encoding="utf-8")

    original_copy = uploads_dir / f"{task_id}_{Path(filename).name}"
    original_copy.write_bytes(content)

    task = TaskRecord(
        task_id=task_id,
        status=TaskStatus.PENDING,
        filename=filename,
        source_text_path=str(source_path),
        metadata={"original_path": str(original_copy)},
    )
    task_store.create(task)
    run_in_background(lambda: _process_task(repo_root, task_id))
    return task


def _process_task(repo_root: Path, task_id: str) -> None:
    task = task_store.get(task_id)
    if task is None:
        return

    task_store.set_status(task_id, TaskStatus.PROCESSING)

    try:
        source_path = Path(task.source_text_path or "")
        if not source_path.exists():
            raise CursorCliError("No se encontró el texto extraído de la tarea")

        markdown = run_cursor_agent(repo_root, task.filename, source_path)
        task_store.set_status(task_id, TaskStatus.COMPLETED, result_markdown=markdown)
    except Exception as exc:  # noqa: BLE001
        task_store.set_status(task_id, TaskStatus.FAILED, error=str(exc))
