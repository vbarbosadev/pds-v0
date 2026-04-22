from .contracts import ObservabilityRepositoryContract
from .domain import HealthComponent, HealthReport
from ..config import Settings


class ObservabilityService:
    def __init__(
        self,
        settings: Settings,
        repository: ObservabilityRepositoryContract,
    ) -> None:
        self._settings = settings
        self._repository = repository
        self._metrics = {
            "ingestion": {"total": 0, "success": 0, "failure": 0},
            "snapshots": {"total": 0, "success": 0, "failure": 0},
            "training": {"total": 0, "success": 0, "failure": 0},
            "predictions": {"total": 0, "success": 0, "failure": 0},
        }

    def build_health_report(self) -> HealthReport:
        database_ok, database_detail = self._repository.probe_database()
        missing_tables: list[str] = []
        if database_ok:
            missing_tables = self._repository.find_missing_official_tables()

        db_status = "ok" if database_ok and not missing_tables else "error"
        db_details: dict[str, object] = {"message": database_detail}
        if missing_tables:
            db_details["missing_tables"] = missing_tables

        artifacts_ok, artifacts_detail = self._repository.probe_model_artifacts_dir()
        artifacts_status = "ok" if artifacts_ok else "error"
        artifacts_details = {"path": str(artifacts_detail)}

        components = [
            HealthComponent(
                name="application",
                status="ok",
                details={"service": self._settings.service_name},
            ),
            HealthComponent(
                name="database",
                status=db_status,
                details=db_details,
            ),
            HealthComponent(
                name="model_artifacts",
                status=artifacts_status,
                details=artifacts_details,
            ),
        ]

        overall_status = "ok"
        if any(component.status != "ok" for component in components):
            overall_status = "error"

        return HealthReport(
            status=overall_status,
            service=self._settings.service_name,
            components=components,
        )

    def snapshot_metrics(self) -> dict[str, dict[str, int]]:
        return {
            stage: counters.copy()
            for stage, counters in self._metrics.items()
        }

    def record_pipeline_event(self, stage: str, outcome: str) -> None:
        if stage not in self._metrics:
            raise ValueError(f"Unknown pipeline stage: {stage}")
        self._metrics[stage]["total"] += 1
        if outcome not in {"success", "failure"}:
            raise ValueError(f"Unknown outcome: {outcome}")
        self._metrics[stage][outcome] += 1

