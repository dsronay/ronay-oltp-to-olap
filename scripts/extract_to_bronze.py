"""CLI entrypoint to extract source_oltp (or CSVs) into DuckDB bronze layer."""

from __future__ import annotations

import argparse
from pathlib import Path

import duckdb
import psycopg

from ingestion.bronze import extract_postgres_to_bronze, load_csv_to_bronze
from ingestion.config import load_settings
from ingestion.logging_config import configure_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract data into DuckDB bronze schema.")
    parser.add_argument(
        "--source",
        choices=["postgres", "csv"],
        default="postgres",
        help="Extraction source: 'postgres' (source_oltp) or 'csv' (local/sample CSVs).",
    )
    parser.add_argument("--data-dir", type=Path, default=None, help="CSV directory when --source=csv.")
    parser.add_argument(
        "--use-samples",
        action="store_true",
        help="Shortcut for --source=csv using data/samples.",
    )
    parser.add_argument("--duckdb-path", type=Path, default=None, help="Override DuckDB file path.")
    parser.add_argument("--batch-id", type=str, default=None, help="Optional explicit batch_id.")
    args = parser.parse_args(argv)

    settings = load_settings()
    logger = configure_logging(settings.log_level)
    duckdb_path = args.duckdb_path or settings.duckdb_path

    try:
        if args.use_samples or args.source == "csv":
            target_dir = args.data_dir or (settings.samples_dir if args.use_samples else settings.data_dir)
            results = load_csv_to_bronze(
                data_dir=target_dir,
                duckdb_path=duckdb_path,
                batch_id=args.batch_id,
                logger=logger,
            )
        else:
            effective_settings = settings
            if args.duckdb_path is not None:
                from dataclasses import replace

                effective_settings = replace(settings, duckdb_path=args.duckdb_path)
            results = extract_postgres_to_bronze(
                settings=effective_settings,
                batch_id=args.batch_id,
                logger=logger,
            )

        total_rows = sum(r.bronze_rows for r in results)
        logger.info("Bronze ingestion COMPLETED (tables=%d, total_rows=%d).", len(results), total_rows)
        return 0
    except (OSError, ValueError, RuntimeError, psycopg.Error, duckdb.Error) as exc:
        logger.error("Bronze ingestion FAILED: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
