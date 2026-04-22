from pathlib import Path
from typing import Protocol


class ObservabilityRepositoryContract(Protocol):
    def probe_database(self) -> tuple[bool, str]:
        """Validate the database connection."""

    def find_missing_official_tables(self) -> list[str]:
        """List missing official tables."""

    def probe_model_artifacts_dir(self) -> tuple[bool, Path | str]:
        """Validate the model artifacts directory."""

