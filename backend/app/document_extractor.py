from __future__ import annotations

import io
from pathlib import Path

from docx import Document
from fastapi import HTTPException
from pypdf import PdfReader


ALLOWED_EXTENSIONS = {".txt", ".md", ".docx", ".pdf"}


def validate_extension(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato no soportado. Use: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )
    return suffix


def extract_text(filename: str, content: bytes) -> str:
    suffix = validate_extension(filename)

    if suffix in {".txt", ".md"}:
        return _decode_text(content)

    if suffix == ".docx":
        return _extract_docx(content)

    if suffix == ".pdf":
        return _extract_pdf(content)

    raise HTTPException(status_code=400, detail="Formato no soportado")


def _decode_text(content: bytes) -> str:
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise HTTPException(status_code=400, detail="No se pudo decodificar el archivo de texto")


def _extract_docx(content: bytes) -> str:
    try:
        document = Document(io.BytesIO(content))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"No se pudo leer el DOCX: {exc}") from exc

    paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
    if not paragraphs:
        raise HTTPException(status_code=400, detail="El DOCX no contiene texto extraíble")
    return "\n\n".join(paragraphs)


def _extract_pdf(content: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(content))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"No se pudo leer el PDF: {exc}") from exc

    pages: list[str] = []
    for page in reader.pages:
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(text)

    if not pages:
        raise HTTPException(status_code=400, detail="El PDF no contiene texto extraíble")
    return "\n\n".join(pages)
