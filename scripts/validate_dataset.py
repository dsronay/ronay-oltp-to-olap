"""CLI entrypoint to validate Olist CSV dataset files."""

from __future__ import annotations

import argparse
from pathlib import Path

from ingestion.config import load_settings
from ingestion.logging_config import configure_logging
from ingestion.validators import validate_dataset


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Olist source CSV files.")
    parser.add_argument("--data-dir", type=Path, default=None, help="Directory containing CSV files.")
    parser.add_argument(
        "--use-samples",
        action="store_true",
        help="Validate synthetic sample CSVs in data/samples instead of data/raw.",
    )
    args = parser.parse_args(argv)

    settings = load_settings()
    logger = configure_logging(settings.log_level)

    target_dir = args.data_dir or (settings.samples_dir if args.use_samples else settings.data_dir)
    logger.info("Validating dataset in: %s", target_dir)

    report = validate_dataset(target_dir)
    for res in report.results:
        status = "OK" if res.is_valid else "FAIL"
        logger.info(
            "[%s] %-30s rows=%-8d missing_cols=%s error=%s",
            status,
            res.entity,
            res.row_count,
            list(res.missing_columns),
            res.error,
        )

    if not report.is_valid:
        logger.error("Dataset validation FAILED.")
        return 1

    logger.info("Dataset validation PASSED (total_rows=%d).", report.total_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
