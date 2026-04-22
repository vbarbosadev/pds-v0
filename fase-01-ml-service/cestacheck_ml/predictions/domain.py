from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class PredictionWindow:
    product_id: str
    prediction_date: date
    horizon_days: int

