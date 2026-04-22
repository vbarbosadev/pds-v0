from .contracts import HistoryRepositoryContract
from .domain import HistoryRecord


class HistoryService:
    def __init__(self, repository: HistoryRepositoryContract) -> None:
        self._repository = repository

    def save(self, record: HistoryRecord) -> None:
        self._repository.save(record)

