import json
from pathlib import Path

from app.models.document import DocumentMetadata


class DocumentRepository:
    def __init__(self, metadata_path: Path) -> None:
        self._metadata_path = metadata_path

    def list_documents(self) -> list[DocumentMetadata]:
        if not self._metadata_path.exists():
            return []

        content = self._metadata_path.read_text(encoding="utf-8")
        if not content.strip():
            return []

        records = json.loads(content)
        return [DocumentMetadata.model_validate(record) for record in records]

    def save(self, metadata: DocumentMetadata) -> None:
        documents = self.list_documents()
        documents.append(metadata)
        self._metadata_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [document.model_dump(mode="json") for document in documents]
        self._metadata_path.write_text(
            json.dumps(payload, indent=2),
            encoding="utf-8",
        )
