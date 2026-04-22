from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class IngestionResult:
    processed_items: int
    rejected_items: int


class IngestionRepositoryContract(Protocol):
    """Persistence contract for ingestion."""

