from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.exceptions import EmptyChunksError
from app.models.document import DocumentChunk


class DocumentChunkingService:
    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    def split_text(self, document_id: str, text: str) -> list[DocumentChunk]:
        chunks = self._splitter.split_text(text)
        document_chunks = [
            DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                content=chunk,
            )
            for index, chunk in enumerate(chunks)
            if chunk.strip()
        ]

        if not document_chunks:
            raise EmptyChunksError()
        return document_chunks
