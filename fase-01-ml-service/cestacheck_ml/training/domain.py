from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class TrainingWindow:
    trained_from: date
    trained_to: date

