from collections.abc import Sequence

from sqlalchemy.engine import Engine

from ..db import fetch_catalog_products
from .contracts import CatalogRepositoryContract
from .domain import CatalogProduct


class SqlCatalogRepository(CatalogRepositoryContract):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def list_products(self) -> Sequence[CatalogProduct]:
        return fetch_catalog_products(self._engine)

