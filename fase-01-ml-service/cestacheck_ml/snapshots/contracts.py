from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SnapshotResult:
    generated_snapshots: int


class SnapshotRepositoryContract(Protocol):
    """Persistence contract for snapshots."""

