"""Minimal environment and dependency verification command."""

from __future__ import annotations

import importlib.metadata
import sys

from ingestion.config import get_project_root, load_settings
from ingestion.logging_config import configure_logging


def run_check() -> int:
    """Verify Python runtime, configuration, and core packages."""
    settings = load_settings()
    logger = configure_logging(settings.log_level)

    logger.info("Project root: %s", get_project_root())
    logger.info("Python version: %s", sys.version.split()[0])

    required_packages = ["duckdb", "dbt-core", "dbt-duckdb", "psycopg", "yaml", "dotenv"]
    dist_map = {
        "yaml": "PyYAML",
        "dotenv": "python-dotenv",
    }

    missing: list[str] = []
    for pkg in required_packages:
        dist_name = dist_map.get(pkg, pkg)
        try:
            version = importlib.metadata.version(dist_name)
            logger.info("Package %-14s %s", dist_name, version)
        except importlib.metadata.PackageNotFoundError:
            logger.error("Missing required package: %s", dist_name)
            missing.append(dist_name)

    logger.info("Configured PostgreSQL target: %s", settings.postgres_safe_summary)
    logger.info("Configured DuckDB path: %s", settings.duckdb_path)
    logger.info("Configured raw data dir: %s", settings.data_dir)

    if missing:
        return 1

    logger.info("Foundation environment check PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_check())
