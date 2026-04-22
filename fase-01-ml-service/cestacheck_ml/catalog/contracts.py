from collections.abc import Sequence
from typing import Protocol

from .domain import CatalogProduct


class CatalogRepositoryContract(Protocol):
    def list_products(self) -> Sequence[CatalogProduct]:
        """Return the canonical product catalog."""

