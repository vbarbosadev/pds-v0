from contextlib import asynccontextmanager
import logging
from time import perf_counter

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .bootstrap import ServiceContainer, build_container
from .logging_utils import log_event
from .serving.contracts import AnalyzePriceCommand


logger = logging.getLogger(__name__)


class AnalyzePriceRequest(BaseModel):
    product_key: str = Field(min_length=1)
    price_informed: float = Field(gt=0)
    supermarket: str = ""


@asynccontextmanager
async def lifespan(app: FastAPI):
    container = build_container()
    app.state.container = container
    log_event(logger, "application_started", service=container.settings.service_name)
    try:
        yield
    finally:
        container.shutdown()
        log_event(logger, "application_stopped", service=container.settings.service_name)


app = FastAPI(
    title="CestaCheck Fase 01 ML Service",
    version="0.1.0",
    lifespan=lifespan,
)


def get_container(request: Request) -> ServiceContainer:
    return request.app.state.container


@app.middleware("http")
async def log_requests(request: Request, call_next):
    started_at = perf_counter()
    response = await call_next(request)
    duration_ms = round((perf_counter() - started_at) * 1000, 2)
    log_event(
        logger,
        "http_request_completed",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    return response


@app.get("/")
def root(request: Request) -> dict[str, object]:
    container = get_container(request)
    return {
        "service": container.settings.service_name,
        "phase": "fase-01",
        "status": "bootstrapped",
        "runtime": container.settings.public_runtime_config(),
    }


@app.get("/health/live")
def health_live(request: Request) -> dict[str, object]:
    container = get_container(request)
    return {
        "status": "ok",
        "service": container.settings.service_name,
    }


@app.get("/health")
@app.get("/health/ready")
def health_ready(request: Request) -> JSONResponse:
    container = get_container(request)
    report = container.observability_service.build_health_report()
    status_code = 200 if report.status == "ok" else 503
    return JSONResponse(status_code=status_code, content=report.to_dict())


@app.get("/metrics")
def metrics(request: Request) -> dict[str, object]:
    container = get_container(request)
    return {
        "service": container.settings.service_name,
        "metrics": container.observability_service.snapshot_metrics(),
    }


@app.get("/products")
def list_products(request: Request) -> dict[str, object]:
    container = get_container(request)
    products = container.catalog_service.list_products()
    return {"products": products}


@app.post("/analyze-price")
def analyze_price(payload: AnalyzePriceRequest, request: Request) -> dict[str, object]:
    container = get_container(request)
    result = container.serving_service.analyze_price(
        AnalyzePriceCommand(
            product_key=payload.product_key,
            price_informed=payload.price_informed,
            supermarket=payload.supermarket,
        )
    )
    return result.to_dict()
