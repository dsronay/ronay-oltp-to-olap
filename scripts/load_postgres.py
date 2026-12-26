"""CLI entrypoint to load validated Olist CSV files into PostgreSQL source_oltp."""

from __future__ import annotations

import argparse
from pathlib import Path

import psycopg

from ingestion.config import load_settings
from ingestion.loaders import load_all_to_postgres
from ingestion.logging_config import configure_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load Olist CSV files into PostgreSQL source_oltp.")
    parser.add_argument("--data-dir", type=Path, default=None, help="Directory containing CSV files.")
    parser.add_argument(
        "--use-samples",
        action="store_true",
        help="Load synthetic sample CSVs from data/samples instead of data/raw.",
    )
    args = parser.parse_args(argv)

    settings = load_settings()
    logger = configure_logging(settings.log_level)
    target_dir = args.data_dir or (settings.samples_dir if args.use_samples else settings.data_dir)

    try:
        results = load_all_to_postgres(settings=settings, data_dir=target_dir, logger=logger)
        total_rows = sum(r.db_rows for r in results)
        logger.info("PostgreSQL source_oltp load COMPLETED (tables=%d, total_rows=%d).", len(results), total_rows)
        return 0
    except (OSError, ValueError, RuntimeError, psycopg.Error) as exc:
        logger.error("PostgreSQL load FAILED: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
