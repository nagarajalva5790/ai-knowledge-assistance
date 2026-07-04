from functools import lru_cache

from fastapi import Depends

from app.core.config import Settings, get_settings
from app.core.exceptions import EmbeddingError, VectorStoreError
from app.repositories.document_repository import DocumentRepository
from app.services.document_chunking_service import DocumentChunkingService
from app.services.document_service import DocumentService
from app.services.document_text_extractor import DocumentTextExtractor
from app.services.embedding_service import EmbeddingService, OpenAIEmbeddingService
from app.services.llm_service import LLMService, OpenAILLMService
from app.services.qa_service import QAService
from app.services.vector_store_service import VectorStoreService


@lru_cache
def get_document_text_extractor() -> DocumentTextExtractor:
    return DocumentTextExtractor()


def get_document_chunking_service(
    settings: Settings = Depends(get_settings),
) -> DocumentChunkingService:
    return DocumentChunkingService(settings.chunk_size, settings.chunk_overlap)


def get_document_repository(
    settings: Settings = Depends(get_settings),
) -> DocumentRepository:
    return DocumentRepository(settings.metadata_path)


def get_embedding_service(
    settings: Settings = Depends(get_settings),
) -> EmbeddingService:
    if not settings.openai_api_key:
        raise EmbeddingError(
            "OpenAI API key is required (set OPENAI_API_KEY environment variable)"
        )
    try:
        return OpenAIEmbeddingService(
            api_key=settings.openai_api_key,
            model=settings.embedding_model,
        )
    except Exception as e:
        raise EmbeddingError(f"Failed to initialize embedding service: {str(e)}")


def get_vector_store(
    settings: Settings = Depends(get_settings),
) -> VectorStoreService:
    try:
        return VectorStoreService(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
            collection_name=settings.collection_name,
        )
    except Exception as e:
        raise VectorStoreError(f"Failed to initialize vector store: {str(e)}")


def get_llm_service(
    settings: Settings = Depends(get_settings),
) -> LLMService:
    if not settings.openai_api_key:
        raise EmbeddingError(
            "OpenAI API key is required (set OPENAI_API_KEY environment variable)"
        )
    try:
        return OpenAILLMService(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
        )
    except Exception as e:
        raise EmbeddingError(f"Failed to initialize LLM service: {str(e)}")


def get_qa_service(
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    vector_store: VectorStoreService = Depends(get_vector_store),
    llm_service: LLMService = Depends(get_llm_service),
) -> QAService:
    return QAService(embedding_service, vector_store, llm_service)


def get_document_service(
    settings: Settings = Depends(get_settings),
    repository: DocumentRepository = Depends(get_document_repository),
    text_extractor: DocumentTextExtractor = Depends(get_document_text_extractor),
    chunking_service: DocumentChunkingService = Depends(get_document_chunking_service),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    vector_store: VectorStoreService = Depends(get_vector_store),
) -> DocumentService:
    return DocumentService(
        settings,
        repository,
        text_extractor,
        chunking_service,
        embedding_service,
        vector_store,
    )
