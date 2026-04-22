from dataclasses import dataclass
from pathlib import Path
import os


DEFAULT_DATABASE_URL = "postgresql://cestacheck:cestacheck123@db:5432/cestacheck"


def _parse_bool(name: str, default: bool) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    normalized = raw_value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"Invalid boolean value for {name}: {raw_value}")


def _parse_int(name: str, default: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    return int(raw_value)


@dataclass(frozen=True)
class Settings:
    service_name: str
    database_url: str
    model_artifacts_dir: Path
    default_train_window_days: int
    default_prediction_horizon_days: int
    enable_statistical_fallback: bool
    enable_persisted_predictions: bool

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            service_name="fase-01-ml-service",
            database_url=os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL),
            model_artifacts_dir=Path(
                os.getenv("MODEL_ARTIFACTS_DIR", "/app/data/models")
            ),
            default_train_window_days=_parse_int("DEFAULT_TRAIN_WINDOW_DAYS", 90),
            default_prediction_horizon_days=_parse_int(
                "DEFAULT_PREDICTION_HORIZON_DAYS",
                7,
            ),
            enable_statistical_fallback=_parse_bool(
                "ENABLE_STATISTICAL_FALLBACK",
                True,
            ),
            enable_persisted_predictions=_parse_bool(
                "ENABLE_PERSISTED_PREDICTIONS",
                True,
            ),
        )

    def ensure_runtime_dirs(self) -> None:
        self.model_artifacts_dir.mkdir(parents=True, exist_ok=True)

    def public_runtime_config(self) -> dict[str, object]:
        return {
            "service_name": self.service_name,
            "model_artifacts_dir": str(self.model_artifacts_dir),
            "default_train_window_days": self.default_train_window_days,
            "default_prediction_horizon_days": self.default_prediction_horizon_days,
            "enable_statistical_fallback": self.enable_statistical_fallback,
            "enable_persisted_predictions": self.enable_persisted_predictions,
        }
