from dataclasses import dataclass


@dataclass(frozen=True)
class AnalyzePriceCommand:
    product_key: str
    price_informed: float
    supermarket: str = ""

