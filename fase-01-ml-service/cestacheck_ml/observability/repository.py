from pathlib import Path

from sqlalchemy.engine import Engine

from ..db import find_missing_official_tables, probe_database


class ObservabilityRepository:
    def __init__(self, engine: Engine, model_artifacts_dir: Path) -> None:
        self._engine = engine
        self._model_artifacts_dir = model_artifacts_dir

    def probe_database(self) -> tuple[bool, str]:
        return probe_database(self._engine)

    def find_missing_official_tables(self) -> list[str]:
        return find_missing_official_tables(self._engine)

    def probe_model_artifacts_dir(self) -> tuple[bool, Path | str]:
        if not self._model_artifacts_dir.exists():
            return False, "directory not found"
        if not self._model_artifacts_dir.is_dir():
            return False, "path is not a directory"
        return True, self._model_artifacts_dir

