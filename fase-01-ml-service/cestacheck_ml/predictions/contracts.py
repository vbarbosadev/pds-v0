from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class PredictionBatchResult:
    generated_predictions: int


class PredictionRepositoryContract(Protocol):
    """Persistence contract for generated predictions."""

