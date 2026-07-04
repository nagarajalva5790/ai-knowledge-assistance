from abc import ABC, abstractmethod

from app.core.logging import get_logger

logger = get_logger(__name__)


class EmbeddingService(ABC):
    """Abstract base class for embedding services."""

    @abstractmethod
    def embed_text(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        pass

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        pass


class OpenAIEmbeddingService(EmbeddingService):
    """OpenAI embedding service using langchain."""

    def __init__(self, api_key: str, model: str = "text-embedding-3-small") -> None:
        if not api_key:
            raise ValueError("OpenAI API key is required")
        self._api_key = api_key
        self._model = model
        self._embedder = self._initialize_embedder()

    def _initialize_embedder(self):
        """Initialize the OpenAI embedder."""
        try:
            from langchain_openai import OpenAIEmbeddings

            return OpenAIEmbeddings(
                api_key=self._api_key,
                model=self._model,
            )
        except ImportError as e:
            logger.error("Failed to import OpenAIEmbeddings", extra={"error": str(e)})
            raise

    def embed_text(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        try:
            embeddings = self._embedder.embed_documents([text])
            return embeddings[0]
        except Exception as e:
            logger.error(
                "Failed to embed text",
                extra={"error": str(e), "text_length": len(text)},
            )
            raise

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        if not texts:
            return []
        try:
            return self._embedder.embed_documents(texts)
        except Exception as e:
            logger.error(
                "Failed to embed batch",
                extra={"error": str(e), "batch_size": len(texts)},
            )
            raise
