from .contracts import HistoryRepositoryContract
from .domain import HistoryRecord


class HistoryRepository(HistoryRepositoryContract):
    def save(self, record: HistoryRecord) -> None:
        raise NotImplementedError("History persistence starts in a later phase")

