from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .config import settings


class CursorCliError(Exception):
    pass


def resolve_cli_command() -> str:
    configured = settings.cursor_cli_command.strip()
    if configured:
        if shutil.which(configured):
            return configured
        if configured == "agent" and shutil.which("cursor-agent"):
            return "cursor-agent"

    for candidate in ("agent", "cursor-agent", "cursor"):
        if shutil.which(candidate):
            return candidate

    raise CursorCliError(
        "No se encontró el CLI de Cursor. Instale Cursor CLI y asegure que 'agent' esté en PATH."
    )


def build_prompt(source_filename: str, source_text_path: Path) -> str:
    return f"""Genera historias de usuario en español con criterios de aceptación en formato Markdown.

Instrucciones obligatorias:
1. Lee y sigue el skill `.cursor/skills/requirements/user-stories-generation/SKILL.md`.
2. Lee el documento fuente en `{source_text_path.as_posix()}` (archivo original: {source_filename}).
3. Convierte el contenido en historias de usuario usando el formato estándar del skill (US-[ID], Como/Quiero/Para, criterios de aceptación).
4. Responde ÚNICAMENTE con el Markdown final de las historias generadas, sin explicaciones adicionales.
5. Incluye una sección de resumen del backlog al final si aplica.
"""


def run_cursor_agent(workspace_root: Path, source_filename: str, source_text_path: Path) -> str:
    if not os.environ.get("CURSOR_API_KEY"):
        raise CursorCliError("Falta la variable de entorno CURSOR_API_KEY")

    cli = resolve_cli_command()
    prompt = build_prompt(source_filename, source_text_path)

    command = [cli, "--print", "--output-format", "text"]
    if settings.cursor_model:
        command.extend(["--model", settings.cursor_model])
    command.extend(["--workspace", str(workspace_root), prompt])

    try:
        completed = subprocess.run(
            command,
            cwd=str(workspace_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=settings.task_timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise CursorCliError(f"La tarea excedió el timeout de {settings.task_timeout_seconds}s") from exc
    except FileNotFoundError as exc:
        raise CursorCliError(f"No se pudo ejecutar el CLI de Cursor: {cli}") from exc

    if completed.returncode != 0:
        stderr = (completed.stderr or "").strip()
        stdout = (completed.stdout or "").strip()
        detail = stderr or stdout or f"Cursor CLI terminó con código {completed.returncode}"
        raise CursorCliError(detail)

    output = (completed.stdout or "").strip()
    if not output:
        raise CursorCliError("Cursor CLI no devolvió contenido")

    return _normalize_cli_output(output)


def _normalize_cli_output(raw_output: str) -> str:
    trimmed = raw_output.strip()
    if trimmed.startswith("{") or trimmed.startswith("["):
        try:
            payload = json.loads(trimmed)
        except json.JSONDecodeError:
            return trimmed

        if isinstance(payload, dict):
            for key in ("result", "output", "text", "content"):
                value = payload.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()

    return trimmed
