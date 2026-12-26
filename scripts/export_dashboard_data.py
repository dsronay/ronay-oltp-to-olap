"""CLI entrypoint to export Gold layer metrics to static JSON for the BI dashboard."""

from __future__ import annotations

import argparse
from pathlib import Path

from ingestion.config import get_project_root, load_settings
from ingestion.dashboard_export import export_dashboard_json
from ingestion.logging_config import configure_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export Gold metrics to dashboard JSON.")
    parser.add_argument("--duckdb-path", type=Path, default=None, help="Override DuckDB path.")
    parser.add_argument(
        "--output",
        type=Path,
        default=get_project_root() / "dashboard" / "data" / "dashboard_data.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    settings = load_settings()
    logger = configure_logging(settings.log_level)
    duckdb_path = args.duckdb_path or settings.duckdb_path

    out = export_dashboard_json(duckdb_path=duckdb_path, output_path=args.output)
    logger.info("Exported dashboard data to: %s", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
