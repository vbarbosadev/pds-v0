from dataclasses import dataclass


@dataclass(frozen=True)
class IngestionCommand:
    source_name: str
    source_reference: str

