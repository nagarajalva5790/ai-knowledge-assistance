from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentUploadResponse(BaseModel):
    document_id: str
    status: str

    model_config = ConfigDict(extra="forbid")


class DocumentResponse(BaseModel):
    document_id: str
    filename: str
    content_type: str
    stored_path: str
    extracted_text_path: str
    chunks_path: str | None
    chunk_count: int
    uploaded_at: datetime

    model_config = ConfigDict(extra="forbid")
