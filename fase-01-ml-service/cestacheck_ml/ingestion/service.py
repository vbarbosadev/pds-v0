from .contracts import IngestionResult
from .domain import IngestionCommand


class IngestionService:
    def ingest(self, command: IngestionCommand) -> IngestionResult:
        raise NotImplementedError(
            f"Ingestion not implemented yet for source {command.source_name}"
        )

