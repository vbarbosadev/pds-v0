from .contracts import PredictionBatchResult
from .domain import PredictionWindow


class PredictionService:
    def generate(self, window: PredictionWindow) -> PredictionBatchResult:
        raise NotImplementedError(
            f"Prediction generation not implemented for product {window.product_id}"
        )

