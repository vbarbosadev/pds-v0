from .contracts import AnalyzePriceCommand
from .domain import PriceAnalysisResult


class ServingService:
    def analyze_price(self, command: AnalyzePriceCommand) -> PriceAnalysisResult:
        return PriceAnalysisResult(
            product_key=command.product_key,
            price_informed=command.price_informed,
            verdict="INDISPONIVEL",
            message="Analise online ainda nao implementada na fase-01.",
            historical_mean=None,
            historical_std=None,
            sample_size=0,
            price_range={},
        )

