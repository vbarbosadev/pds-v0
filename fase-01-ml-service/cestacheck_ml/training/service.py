from .contracts import TrainingResult
from .domain import TrainingWindow


class TrainingService:
    def train(self, window: TrainingWindow) -> TrainingResult:
        raise NotImplementedError(
            f"Training not implemented for range {window.trained_from} to {window.trained_to}"
        )

