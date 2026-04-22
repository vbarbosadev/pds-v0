from pathlib import Path
import shutil

from cestacheck_ml.config import Settings


def _prepare_workdir(name: str) -> Path:
    workdir = Path(__file__).resolve().parent / ".workdir" / name
    if workdir.exists():
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    return workdir


def test_settings_from_env(monkeypatch) -> None:
    workdir = _prepare_workdir("config-from-env")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://user:pass@localhost:5432/testdb",
    )
    monkeypatch.setenv("MODEL_ARTIFACTS_DIR", str(workdir / "models"))
    monkeypatch.setenv("DEFAULT_TRAIN_WINDOW_DAYS", "120")
    monkeypatch.setenv("DEFAULT_PREDICTION_HORIZON_DAYS", "14")
    monkeypatch.setenv("ENABLE_STATISTICAL_FALLBACK", "false")
    monkeypatch.setenv("ENABLE_PERSISTED_PREDICTIONS", "true")

    settings = Settings.from_env()

    assert settings.database_url == "postgresql://user:pass@localhost:5432/testdb"
    assert settings.model_artifacts_dir == workdir / "models"
    assert settings.default_train_window_days == 120
    assert settings.default_prediction_horizon_days == 14
    assert settings.enable_statistical_fallback is False
    assert settings.enable_persisted_predictions is True


def test_ensure_runtime_dirs_creates_models_directory() -> None:
    workdir = _prepare_workdir("config-runtime-dir")
    settings = Settings(
        service_name="fase-01-ml-service",
        database_url="postgresql://example",
        model_artifacts_dir=workdir / "artifacts",
        default_train_window_days=90,
        default_prediction_horizon_days=7,
        enable_statistical_fallback=True,
        enable_persisted_predictions=True,
    )

    settings.ensure_runtime_dirs()

    assert settings.model_artifacts_dir.exists()
    assert settings.model_artifacts_dir.is_dir()
