from app.core.logging import get_logger
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.vector_store_service import VectorStoreService

logger = get_logger(__name__)


class QAService:
    """Question Answering service."""

    INSUFFICIENT_CONTEXT_THRESHOLD = 0.5

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: VectorStoreService,
        llm_service: LLMService,
    ) -> None:
        self._embedding_service = embedding_service
        self._vector_store = vector_store
        self._llm_service = llm_service

    def answer_question(
        self,
        question: str,
        top_k: int = 5,
    ) -> dict:
        """
        Answer a question using retrieved context.

        Returns:
            Dictionary with:
            - answer: The generated answer
            - sources: List of source documents with metadata
            - chunks: Retrieved chunks used for context
            - confidence: Confidence score (0-1)
        """
        logger.info(
            "Processing question",
            extra={"question_length": len(question), "top_k": top_k},
        )

        # Generate question embedding
        try:
            question_embedding = self._embedding_service.embed_text(question)
        except Exception as e:
            logger.error("Failed to embed question", extra={"error": str(e)})
            raise

        # Retrieve relevant chunks from vector store
        try:
            retrieved = self._vector_store.retrieve_vectors(
                query_embedding=question_embedding,
                limit=top_k,
            )
        except Exception as e:
            logger.error("Failed to retrieve vectors", extra={"error": str(e)})
            raise

        logger.info(
            "Retrieved chunks",
            extra={"chunk_count": len(retrieved), "scores": [r["score"] for r in retrieved]},
        )

        # Check if context is sufficient
        if not retrieved:
            logger.warning("No relevant context found for question")
            return {
                "answer": "I could not find relevant information in the uploaded documents to answer this question.",
                "sources": [],
                "chunks": [],
                "confidence": 0.0,
            }

        # Get top chunk confidence score
        top_score = retrieved[0]["score"] if retrieved else 0.0
        if top_score < self.INSUFFICIENT_CONTEXT_THRESHOLD:
            logger.warning(
                "Low confidence context retrieved",
                extra={"top_score": top_score, "threshold": self.INSUFFICIENT_CONTEXT_THRESHOLD},
            )
            return {
                "answer": "The retrieved context has low confidence. I could not reliably answer this question from the uploaded documents.",
                "sources": self._extract_sources(retrieved),
                "chunks": retrieved,
                "confidence": top_score,
            }

        # Build prompt with context
        context = self._build_context(retrieved)
        prompt = self._build_prompt(question, context)

        # Generate answer using LLM
        try:
            answer = self._llm_service.generate_answer(prompt)
        except Exception as e:
            logger.error("Failed to generate answer", extra={"error": str(e)})
            raise

        logger.info(
            "Answer generated",
            extra={
                "answer_length": len(answer),
                "confidence": top_score,
                "retrieved_chunks": len(retrieved),
            },
        )

        return {
            "answer": answer,
            "sources": self._extract_sources(retrieved),
            "chunks": retrieved,
            "confidence": float(top_score),
        }

    def _build_context(self, retrieved: list[dict]) -> str:
        """Build context string from retrieved chunks."""
        context_parts = []
        for i, chunk in enumerate(retrieved, 1):
            context_parts.append(
                f"Document {i} ({chunk['filename']} - Chunk {chunk['chunk_index']}):\n{chunk['chunk_text']}"
            )
        return "\n\n---\n\n".join(context_parts)

    def _build_prompt(self, question: str, context: str) -> str:
        """Build prompt for LLM."""
        return f"""You are a helpful assistant answering questions based on provided documents.

CONTEXT:
{context}

QUESTION:
{question}

Please answer the question based only on the context provided above. If the answer cannot be found in the context, say so explicitly."""

    def _extract_sources(self, retrieved: list[dict]) -> list[dict]:
        """Extract unique sources from retrieved chunks."""
        sources = {}
        for chunk in retrieved:
            key = chunk["document_id"]
            if key not in sources:
                sources[key] = {
                    "document_id": chunk["document_id"],
                    "filename": chunk["filename"],
                    "chunk_indices": [],
                }
            if chunk["chunk_index"] not in sources[key]["chunk_indices"]:
                sources[key]["chunk_indices"].append(chunk["chunk_index"])

        return list(sources.values())
