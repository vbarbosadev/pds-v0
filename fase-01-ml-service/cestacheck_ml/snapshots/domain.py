from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class SnapshotWindow:
    product_id: str
    snapshot_date: date
    window_days: int

