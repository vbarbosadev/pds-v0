from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class PriceAnalysisResult:
    product_key: str
    price_informed: float
    verdict: str
    message: str
    historical_mean: float | None
    historical_std: float | None
    sample_size: int
    price_range: dict[str, float]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

