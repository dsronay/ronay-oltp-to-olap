"""Environment and project configuration loader."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    """Typed runtime settings loaded from environment variables."""

    postgres_host: str
    postgres_port: int
    postgres_db: str
    postgres_user: str
    postgres_password: str
    duckdb_path: Path
    data_dir: Path
    samples_dir: Path
    reports_dir: Path
    log_level: str

    @property
    def postgres_dsn(self) -> str:
        """Build a PostgreSQL connection string without logging secrets."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def postgres_safe_summary(self) -> str:
        """Return a redacted PostgreSQL target summary safe for logs."""
        return f"postgresql://{self.postgres_user}:***@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"


def load_settings(env_file: Path | None = None) -> Settings:
    """Load settings from optional .env file and environment variables."""
    root = get_project_root()
    target_env = env_file if env_file is not None else root / ".env"
    if target_env.exists():
        load_dotenv(dotenv_path=target_env, override=False)

    def _resolve(raw_path: str) -> Path:
        p = Path(raw_path)
        return p if p.is_absolute() else (root / p).resolve()

    return Settings(
        postgres_host=os.getenv("POSTGRES_HOST", "localhost"),
        postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
        postgres_db=os.getenv("POSTGRES_DB", "olist_source"),
        postgres_user=os.getenv("POSTGRES_USER", "warehouse_user"),
        postgres_password=os.getenv("POSTGRES_PASSWORD", "change_me"),
        duckdb_path=_resolve(os.getenv("DUCKDB_PATH", "./data/warehouse/olist_analytics.duckdb")),
        data_dir=_resolve(os.getenv("DATA_DIR", "./data/raw")),
        samples_dir=_resolve(os.getenv("SAMPLES_DIR", "./data/samples")),
        reports_dir=_resolve(os.getenv("REPORTS_DIR", "./reports")),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )
