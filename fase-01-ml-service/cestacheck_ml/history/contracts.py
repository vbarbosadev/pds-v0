from typing import Protocol

from .domain import HistoryRecord


class HistoryRepositoryContract(Protocol):
    def save(self, record: HistoryRecord) -> None:
        """Persist a history record."""

