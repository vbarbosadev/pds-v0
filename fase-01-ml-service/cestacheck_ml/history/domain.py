from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class HistoryRecord:
    product_id: str
    price: float
    observed_at: datetime

