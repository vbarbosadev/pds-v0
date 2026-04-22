from .contracts import SnapshotResult
from .domain import SnapshotWindow


class SnapshotService:
    def generate(self, window: SnapshotWindow) -> SnapshotResult:
        raise NotImplementedError(
            f"Snapshot generation not implemented for product {window.product_id}"
        )

