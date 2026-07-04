from qdrant_client import QdrantClient
from qdrant_client.http import models

from app.core.logging import get_logger
from app.models.document import DocumentChunk

logger = get_logger(__name__)


class VectorStoreService:
    """Service for managing vector storage in Qdrant."""

    EMBEDDING_DIMENSION = 1536  # For text-embedding-3-small

    def __init__(
        self,
        url: str,
        api_key: str = "",
        collection_name: str = "documents",
        embedding_dimension: int = EMBEDDING_DIMENSION,
    ) -> None:
        self._url = url
        self._api_key = api_key
        self._collection_name = collection_name
        self._embedding_dimension = embedding_dimension
        self._client = self._initialize_client()

    def _initialize_client(self) -> QdrantClient:
        """Initialize Qdrant client."""
        try:
            if self._api_key:
                return QdrantClient(url=self._url, api_key=self._api_key)
            else:
                return QdrantClient(url=self._url)
        except Exception as e:
            logger.error(
                "Failed to initialize Qdrant client",
                extra={"error": str(e), "url": self._url},
            )
            raise

    def create_collection_if_not_exists(self) -> None:
        """Create Qdrant collection if it doesn't exist."""
        try:
            collections = self._client.get_collections()
            collection_names = {c.name for c in collections.collections}

            if self._collection_name not in collection_names:
                logger.info(
                    "Creating Qdrant collection",
                    extra={"collection_name": self._collection_name},
                )
                self._client.create_collection(
                    collection_name=self._collection_name,
                    vectors_config=models.VectorParams(
                        size=self._embedding_dimension,
                        distance=models.Distance.COSINE,
                    ),
                )
            else:
                logger.info(
                    "Collection already exists",
                    extra={"collection_name": self._collection_name},
                )
        except Exception as e:
            logger.error(
                "Failed to create collection",
                extra={"error": str(e), "collection_name": self._collection_name},
            )
            raise

    def check_document_exists(self, document_id: str) -> bool:
        """Check if a document has already been indexed."""
        try:
            response = self._client.scroll(
                collection_name=self._collection_name,
                limit=1,
                scroll_filter=models.Filter(
                    must=[
                        models.HasIdCondition(
                            has_id=[document_id],
                        ),
                    ],
                ),
            )
            return len(response[0]) > 0
        except Exception as e:
            logger.error(
                "Failed to check document existence",
                extra={"error": str(e), "document_id": document_id},
            )
            return False

    def store_vectors(
        self,
        document_id: str,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
        filename: str,
    ) -> int:
        """Store vectors with metadata in Qdrant."""
        if len(chunks) != len(embeddings):
            raise ValueError("Number of chunks must match number of embeddings")

        try:
            points = []
            for chunk, embedding in zip(chunks, embeddings):
                point = models.PointStruct(
                    id=self._generate_point_id(document_id, chunk.chunk_index),
                    vector=embedding,
                    payload={
                        "document_id": document_id,
                        "filename": filename,
                        "chunk_index": chunk.chunk_index,
                        "chunk_text": chunk.content,
                    },
                )
                points.append(point)

            self._client.upsert(
                collection_name=self._collection_name,
                points=points,
            )

            logger.info(
                "Vectors stored in Qdrant",
                extra={
                    "document_id": document_id,
                    "chunk_count": len(chunks),
                    "collection_name": self._collection_name,
                },
            )
            return len(points)

        except Exception as e:
            logger.error(
                "Failed to store vectors",
                extra={"error": str(e), "document_id": document_id},
            )
            raise

    def retrieve_vectors(
        self,
        query_embedding: list[float],
        limit: int = 5,
    ) -> list[dict]:
        """Retrieve vectors similar to query embedding."""
        try:
            results = self._client.search(
                collection_name=self._collection_name,
                query_vector=query_embedding,
                limit=limit,
            )

            retrieved = []
            for result in results:
                retrieved.append(
                    {
                        "score": result.score,
                        "document_id": result.payload.get("document_id"),
                        "filename": result.payload.get("filename"),
                        "chunk_index": result.payload.get("chunk_index"),
                        "chunk_text": result.payload.get("chunk_text"),
                    }
                )

            logger.info(
                "Vectors retrieved from Qdrant",
                extra={"query_results": len(retrieved), "limit": limit},
            )
            return retrieved

        except Exception as e:
            logger.error(
                "Failed to retrieve vectors",
                extra={"error": str(e), "limit": limit},
            )
            raise

    @staticmethod
    def _generate_point_id(document_id: str, chunk_index: int) -> int:
        """Generate a unique point ID from document_id and chunk_index."""
        hash_val = hash(f"{document_id}_{chunk_index}")
        return abs(hash_val) % (2**63 - 1)
