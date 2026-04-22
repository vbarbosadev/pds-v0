from .contracts import CatalogRepositoryContract


class CatalogService:
    def __init__(self, repository: CatalogRepositoryContract) -> None:
        self._repository = repository

    def list_products(self) -> list[dict[str, str]]:
        return [product.to_dict() for product in self._repository.list_products()]

