from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_qa_service
from app.schemas.query import QueryRequest, QueryResponse
from app.services.qa_service import QAService

router = APIRouter(prefix="/query", tags=["query"])


@router.post(
    "",
    response_model=QueryResponse,
    status_code=status.HTTP_200_OK,
)
async def query(
    request: QueryRequest,
    qa_service: QAService = Depends(get_qa_service),
) -> QueryResponse:
    """Query the knowledge base with a question."""
    result = qa_service.answer_question(
        question=request.question,
        top_k=request.top_k,
    )
    return QueryResponse(
        answer=result["answer"],
        confidence=result["confidence"],
        sources=result["sources"],
        chunks=result["chunks"],
    )
