from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class TrainingResult:
    training_run_id: str
    status: str


class TrainingRepositoryContract(Protocol):
    """Persistence contract for training runs."""

