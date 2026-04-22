from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class CatalogProduct:
    id: str
    canonical_key: str
    name: str
    category: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

