from fastapi import APIRouter, Depends, File, UploadFile, status

from app.api.dependencies import get_document_service
from app.models.document import DocumentMetadata
from app.schemas.document import DocumentResponse, DocumentUploadResponse
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_200_OK,
)
async def upload_document(
    file: UploadFile = File(...),
    document_service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse:
    metadata = await document_service.upload_document(file)
    return DocumentUploadResponse(document_id=metadata.id, status="indexed")


@router.get(
    "",
    response_model=list[DocumentResponse],
    status_code=status.HTTP_200_OK,
)
async def list_documents(
    document_service: DocumentService = Depends(get_document_service),
) -> list[DocumentResponse]:
    documents = document_service.list_documents()
    return [_to_document_response(document) for document in documents]


def _to_document_response(document: DocumentMetadata) -> DocumentResponse:
    chunks_path = str(document.chunks_path) if document.chunks_path else None
    return DocumentResponse(
        document_id=document.id,
        filename=document.filename,
        content_type=document.content_type,
        stored_path=str(document.stored_path),
        extracted_text_path=str(document.extracted_text_path),
        chunks_path=chunks_path,
        chunk_count=document.chunk_count,
        uploaded_at=document.uploaded_at,
    )
