from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from cestacheck_ml import app as app_module
from cestacheck_ml.config import Settings
from cestacheck_ml.observability.domain import HealthComponent, HealthReport
from cestacheck_ml.serving.domain import PriceAnalysisResult


class FakeEngine:
    def dispose(self) -> None:
        return None


@dataclass
class FakeCatalogService:
    products: list[dict[str, str]]

    def list_products(self) -> list[dict[str, str]]:
        return self.products


@dataclass
class FakeObservabilityService:
    report: HealthReport
    metrics: dict[str, dict[str, int]]

    def build_health_report(self) -> HealthReport:
        return self.report

    def snapshot_metrics(self) -> dict[str, dict[str, int]]:
        return self.metrics


@dataclass
class FakeServingService:
    result: PriceAnalysisResult

    def analyze_price(self, command: Any) -> PriceAnalysisResult:
        return PriceAnalysisResult(
            product_key=command.product_key,
            price_informed=command.price_informed,
            verdict=self.result.verdict,
            message=self.result.message,
            historical_mean=self.result.historical_mean,
            historical_std=self.result.historical_std,
            sample_size=self.result.sample_size,
            price_range=self.result.price_range,
        )


class FakeContainer:
    def __init__(self, report_status: str = "ok") -> None:
        self.settings = Settings(
            service_name="fase-01-ml-service",
            database_url="postgresql://example",
            model_artifacts_dir=Path("/tmp/models"),
            default_train_window_days=90,
            default_prediction_horizon_days=7,
            enable_statistical_fallback=True,
            enable_persisted_predictions=True,
        )
        self.engine = FakeEngine()
        self.catalog_service = FakeCatalogService(
            products=[
                {
                    "id": "prod-1",
                    "canonical_key": "arroz_agulhinha_1kg",
                    "name": "Arroz Agulhinha 1kg",
                    "category": "arroz",
                }
            ]
        )
        self.observability_service = FakeObservabilityService(
            report=HealthReport(
                status=report_status,
                service="fase-01-ml-service",
                components=[
                    HealthComponent("application", "ok", {}),
                    HealthComponent(
                        "database",
                        "ok" if report_status == "ok" else "error",
                        {},
                    ),
                    HealthComponent("model_artifacts", "ok", {}),
                ],
            ),
            metrics={
                "ingestion": {"total": 0, "success": 0, "failure": 0},
                "snapshots": {"total": 0, "success": 0, "failure": 0},
                "training": {"total": 0, "success": 0, "failure": 0},
                "predictions": {"total": 0, "success": 0, "failure": 0},
            },
        )
        self.serving_service = FakeServingService(
            result=PriceAnalysisResult(
                product_key="arroz_agulhinha_1kg",
                price_informed=5.79,
                verdict="INDISPONIVEL",
                message="Analise online ainda nao implementada na fase-01.",
                historical_mean=None,
                historical_std=None,
                sample_size=0,
                price_range={},
            )
        )

    def shutdown(self) -> None:
        self.engine.dispose()


def test_root_and_metrics_endpoints(monkeypatch) -> None:
    monkeypatch.setattr(app_module, "build_container", lambda: FakeContainer())

    with TestClient(app_module.app) as client:
        root_response = client.get("/")
        metrics_response = client.get("/metrics")

    assert root_response.status_code == 200
    assert root_response.json()["phase"] == "fase-01"
    assert root_response.json()["runtime"]["enable_persisted_predictions"] is True
    assert metrics_response.status_code == 200
    assert "ingestion" in metrics_response.json()["metrics"]


def test_health_ready_returns_503_when_dependencies_fail(monkeypatch) -> None:
    monkeypatch.setattr(
        app_module,
        "build_container",
        lambda: FakeContainer(report_status="error"),
    )

    with TestClient(app_module.app) as client:
        response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "error"


def test_products_and_analyze_price_endpoints(monkeypatch) -> None:
    monkeypatch.setattr(app_module, "build_container", lambda: FakeContainer())

    with TestClient(app_module.app) as client:
        products_response = client.get("/products")
        analysis_response = client.post(
            "/analyze-price",
            json={
                "product_key": "arroz_agulhinha_1kg",
                "price_informed": 5.79,
                "supermarket": "Mercado Exemplo",
            },
        )

    assert products_response.status_code == 200
    assert products_response.json()["products"][0]["canonical_key"] == "arroz_agulhinha_1kg"
    assert analysis_response.status_code == 200
    assert analysis_response.json()["verdict"] == "INDISPONIVEL"
