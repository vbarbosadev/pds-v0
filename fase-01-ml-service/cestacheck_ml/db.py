from collections.abc import Sequence

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from .catalog.domain import CatalogProduct
from .config import Settings


REQUIRED_OFFICIAL_TABLES = frozenset(
    {
        "products",
        "supermarkets",
        "price_history",
        "price_snapshots",
        "ai_training_runs",
        "ai_price_predictions",
    }
)


def create_db_engine(settings: Settings) -> Engine:
    return create_engine(settings.database_url, future=True, pool_pre_ping=True)


def probe_database(engine: Engine) -> tuple[bool, str]:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True, "database connection ok"
    except SQLAlchemyError as exc:
        return False, str(exc)


def fetch_public_tables(engine: Engine) -> set[str]:
    with engine.connect() as connection:
        result = connection.execute(
            text(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                """
            )
        )
        return {row[0] for row in result}


def find_missing_official_tables(engine: Engine) -> list[str]:
    existing_tables = fetch_public_tables(engine)
    return sorted(REQUIRED_OFFICIAL_TABLES - existing_tables)


def fetch_catalog_products(engine: Engine) -> Sequence[CatalogProduct]:
    try:
        with engine.connect() as connection:
            rows = connection.execute(
                text(
                    """
                    SELECT
                        id::text AS id,
                        canonical_key,
                        name,
                        COALESCE(category, '') AS category
                    FROM products
                    ORDER BY name
                    """
                )
            )
            return [
                CatalogProduct(
                    id=row.id,
                    canonical_key=row.canonical_key,
                    name=row.name,
                    category=row.category,
                )
                for row in rows
            ]
    except SQLAlchemyError:
        return []

