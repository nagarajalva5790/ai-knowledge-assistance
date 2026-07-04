from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

from app.core.exceptions import EmptyDocumentError, UnsupportedDocumentTypeError

SUPPORTED_DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".txt"}


class DocumentTextExtractor:
    def extract(self, file_path: Path) -> str:
        extension = file_path.suffix.lower()
        if extension == ".pdf":
            text = self._extract_pdf(file_path)
        elif extension == ".docx":
            text = self._extract_docx(file_path)
        elif extension == ".txt":
            text = file_path.read_text(encoding="utf-8")
        else:
            raise UnsupportedDocumentTypeError(
                f"Unsupported document type: {extension or 'unknown'}"
            )

        cleaned_text = text.strip()
        if not cleaned_text:
            raise EmptyDocumentError()
        return cleaned_text

    def _extract_pdf(self, file_path: Path) -> str:
        reader = PdfReader(str(file_path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    def _extract_docx(self, file_path: Path) -> str:
        document = DocxDocument(str(file_path))
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        return "\n".join(paragraphs)
