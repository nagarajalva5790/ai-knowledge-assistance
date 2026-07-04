from pydantic import BaseModel, ConfigDict, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=5000)
    top_k: int = Field(default=5, ge=1, le=20)

    model_config = ConfigDict(extra="forbid")


class SourceDocument(BaseModel):
    document_id: str
    filename: str
    chunk_indices: list[int]

    model_config = ConfigDict(extra="forbid")


class RetrievedChunk(BaseModel):
    score: float
    document_id: str
    filename: str
    chunk_index: int
    chunk_text: str

    model_config = ConfigDict(extra="forbid")


class QueryResponse(BaseModel):
    answer: str
    confidence: float = Field(ge=0.0, le=1.0)
    sources: list[SourceDocument]
    chunks: list[RetrievedChunk] | None = None

    model_config = ConfigDict(extra="forbid")
