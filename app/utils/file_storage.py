import json
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.exceptions import DocumentStorageError
from app.models.document import DocumentChunk


async def save_upload_file(
    upload_file: UploadFile,
    destination_dir: Path,
) -> tuple[str, Path]:
    original_name = Path(upload_file.filename or "document").name
    suffix = Path(original_name).suffix.lower()
    document_id = str(uuid4())
    stored_path = destination_dir / f"{document_id}{suffix}"

    try:
        destination_dir.mkdir(parents=True, exist_ok=True)
        content = await upload_file.read()
        stored_path.write_bytes(content)
    except OSError as exc:
        raise DocumentStorageError() from exc
    finally:
        await upload_file.close()

    return document_id, stored_path


def write_extracted_text(text: str, document_id: str, destination_dir: Path) -> Path:
    extracted_path = destination_dir / f"{document_id}.txt"

    try:
        destination_dir.mkdir(parents=True, exist_ok=True)
        extracted_path.write_text(text, encoding="utf-8")
    except OSError as exc:
        raise DocumentStorageError() from exc

    return extracted_path


def write_document_chunks(
    chunks: list[DocumentChunk],
    document_id: str,
    destination_dir: Path,
) -> Path:
    chunks_path = destination_dir / f"{document_id}.json"

    try:
        destination_dir.mkdir(parents=True, exist_ok=True)
        payload = [chunk.model_dump(mode="json") for chunk in chunks]
        chunks_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except OSError as exc:
        raise DocumentStorageError() from exc

    return chunks_path
