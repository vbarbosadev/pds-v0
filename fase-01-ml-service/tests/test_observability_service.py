from pathlib import Path
import shutil

from cestacheck_ml.config import Settings
from cestacheck_ml.observability.service import ObservabilityService


class FakeObservabilityRepository:
    def __init__(
        self,
        database_ok: bool,
        database_detail: str,
        missing_tables: list[str],
        artifacts_ok: bool,
        artifacts_detail: Path | str,
    ) -> None:
        self._database_ok = database_ok
        self._database_detail = database_detail
        self._missing_tables = missing_tables
        self._artifacts_ok = artifacts_ok
        self._artifacts_detail = artifacts_detail

    def probe_database(self) -> tuple[bool, str]:
        return self._database_ok, self._database_detail

    def find_missing_official_tables(self) -> list[str]:
        return self._missing_tables

    def probe_model_artifacts_dir(self) -> tuple[bool, Path | str]:
        return self._artifacts_ok, self._artifacts_detail


def _prepare_workdir(name: str) -> Path:
    workdir = Path(__file__).resolve().parent / ".workdir" / name
    if workdir.exists():
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    return workdir


def build_settings(workdir: Path) -> Settings:
    return Settings(
        service_name="fase-01-ml-service",
        database_url="postgresql://example",
        model_artifacts_dir=workdir / "models",
        default_train_window_days=90,
        default_prediction_horizon_days=7,
        enable_statistical_fallback=True,
        enable_persisted_predictions=True,
    )


def test_health_report_ok_when_dependencies_are_ready() -> None:
    workdir = _prepare_workdir("observability-ready")
    service = ObservabilityService(
        settings=build_settings(workdir),
        repository=FakeObservabilityRepository(
            database_ok=True,
            database_detail="database connection ok",
            missing_tables=[],
            artifacts_ok=True,
            artifacts_detail=workdir / "models",
        ),
    )

    report = service.build_health_report()

    assert report.status == "ok"
    assert [component.status for component in report.components] == ["ok", "ok", "ok"]


def test_health_report_error_when_official_tables_are_missing() -> None:
    workdir = _prepare_workdir("observability-missing")
    service = ObservabilityService(
        settings=build_settings(workdir),
        repository=FakeObservabilityRepository(
            database_ok=True,
            database_detail="database connection ok",
            missing_tables=["ai_price_predictions", "price_snapshots"],
            artifacts_ok=True,
            artifacts_detail=workdir / "models",
        ),
    )

    report = service.build_health_report()

    assert report.status == "error"
    database_component = report.components[1]
    assert database_component.name == "database"
    assert database_component.details["missing_tables"] == [
        "ai_price_predictions",
        "price_snapshots",
    ]
