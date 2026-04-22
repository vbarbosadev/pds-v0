from dataclasses import dataclass
import logging

from sqlalchemy.engine import Engine

from .catalog.repository import SqlCatalogRepository
from .catalog.service import CatalogService
from .config import Settings
from .db import create_db_engine
from .logging_utils import log_event, setup_logging
from .observability.repository import ObservabilityRepository
from .observability.service import ObservabilityService
from .serving.service import ServingService


logger = logging.getLogger(__name__)


@dataclass
class ServiceContainer:
    settings: Settings
    engine: Engine
    catalog_service: CatalogService
    observability_service: ObservabilityService
    serving_service: ServingService

    def shutdown(self) -> None:
        self.engine.dispose()


def build_container(settings: Settings | None = None) -> ServiceContainer:
    setup_logging()

    resolved_settings = settings or Settings.from_env()
    resolved_settings.ensure_runtime_dirs()

    engine = create_db_engine(resolved_settings)
    observability_repository = ObservabilityRepository(
        engine=engine,
        model_artifacts_dir=resolved_settings.model_artifacts_dir,
    )
    observability_service = ObservabilityService(
        settings=resolved_settings,
        repository=observability_repository,
    )
    catalog_service = CatalogService(SqlCatalogRepository(engine))
    serving_service = ServingService()

    log_event(
        logger,
        "container_built",
        service=resolved_settings.service_name,
        model_artifacts_dir=str(resolved_settings.model_artifacts_dir),
    )

    return ServiceContainer(
        settings=resolved_settings,
        engine=engine,
        catalog_service=catalog_service,
        observability_service=observability_service,
        serving_service=serving_service,
    )

