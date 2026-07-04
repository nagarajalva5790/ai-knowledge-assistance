from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class DocumentChunk(BaseModel):
    document_id: str
    chunk_index: int = Field(ge=0)
    content: str

    model_config = ConfigDict(extra="forbid")


class DocumentMetadata(BaseModel):
    id: str
    filename: str
    content_type: str
    stored_path: Path
    extracted_text_path: Path
    chunks_path: Path | None = None
    chunk_count: int = 0
    uploaded_at: datetime

    model_config = ConfigDict(extra="forbid")
