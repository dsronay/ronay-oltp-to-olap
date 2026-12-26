"""Single-command end-to-end pipeline runner (OLTP -> Bronze -> Silver -> Gold -> BI + Report)."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

import duckdb
import psycopg

from ingestion.bronze import extract_postgres_to_bronze, load_csv_to_bronze
from ingestion.config import get_project_root, load_settings
from ingestion.dashboard_export import export_dashboard_json
from ingestion.loaders import load_all_to_postgres
from ingestion.logging_config import configure_logging
from ingestion.quality_report import collect_quality_metrics, write_quality_reports
from ingestion.validators import validate_dataset


def _run_dbt_command(subcommand: str, duckdb_path: Path) -> tuple[int, str]:
    """Execute a dbt CLI subcommand in the warehouse directory with DUCKDB_PATH set."""
    root = get_project_root()
    dbt_exe = Path(sys.executable).parent / ("dbt.exe" if sys.platform == "win32" else "dbt")
    cmd = [
        str(dbt_exe),
        subcommand,
        "--project-dir",
        str(root / "warehouse"),
        "--profiles-dir",
        str(root / "warehouse"),
    ]
    env = os.environ.copy()
    env["DUCKDB_PATH"] = str(duckdb_path)
    proc = subprocess.run(cmd, cwd=str(root), env=env, capture_output=True, text=True, check=False)
    output = (proc.stdout or "") + "\n" + (proc.stderr or "")
    return proc.returncode, output


def _parse_dbt_test_summary(dbt_output: str, return_code: int) -> dict[str, int]:
    """Extract PASS/ERROR counts from dbt test output when present."""
    for line in reversed(dbt_output.splitlines()):
        if "Done." in line and "PASS=" in line:
            parts = dict(item.split("=", 1) for item in line.split() if "=" in item)
            return {
                "passed": int(parts.get("PASS", 0)),
                "failed": int(parts.get("ERROR", 0)),
            }
    return {"passed": 0, "failed": 0 if return_code == 0 else 1}


def run_pipeline(
    source: str = "postgres",
    use_samples: bool = False,
    data_dir: Path | None = None,
    duckdb_path: Path | None = None,
    reports_dir: Path | None = None,
    dashboard_json: Path | None = None,
) -> int:
    """Run the full end-to-end data warehouse pipeline."""
    settings = load_settings()
    logger = configure_logging(settings.log_level)

    effective_data_dir = data_dir or (settings.samples_dir if use_samples else settings.data_dir)
    effective_duckdb = duckdb_path or settings.duckdb_path
    effective_reports = reports_dir or settings.reports_dir
    effective_dash = dashboard_json or (get_project_root() / "dashboard" / "data" / "dashboard_data.json")
    effective_settings = replace(settings, duckdb_path=effective_duckdb)

    durations: dict[str, float] = {}
    pipeline_start = time.perf_counter()

    try:
        # 1. Validate source CSVs
        t0 = time.perf_counter()
        report = validate_dataset(effective_data_dir)
        if not report.is_valid:
            failed = [r.entity for r in report.results if not r.is_valid]
            raise ValueError(f"Dataset validation failed for: {failed}")
        durations["validate_dataset"] = round(time.perf_counter() - t0, 4)

        # 2. Load PostgreSQL & Extract Bronze (or CSV -> Bronze)
        if source == "postgres":
            t0 = time.perf_counter()
            load_all_to_postgres(settings=effective_settings, data_dir=effective_data_dir, logger=logger)
            durations["load_postgres"] = round(time.perf_counter() - t0, 4)

            t0 = time.perf_counter()
            extract_postgres_to_bronze(settings=effective_settings, logger=logger)
            durations["extract_bronze"] = round(time.perf_counter() - t0, 4)
        else:
            t0 = time.perf_counter()
            load_csv_to_bronze(data_dir=effective_data_dir, duckdb_path=effective_duckdb, logger=logger)
            durations["load_bronze_csv"] = round(time.perf_counter() - t0, 4)

        # 3. dbt run (Silver + Gold)
        t0 = time.perf_counter()
        rc_run, out_run = _run_dbt_command("run", effective_duckdb)
        durations["dbt_run"] = round(time.perf_counter() - t0, 4)
        if rc_run != 0:
            raise RuntimeError(f"dbt run failed:\n{out_run}")

        # 4. dbt test
        t0 = time.perf_counter()
        rc_test, out_test = _run_dbt_command("test", effective_duckdb)
        durations["dbt_test"] = round(time.perf_counter() - t0, 4)
        test_summary = _parse_dbt_test_summary(out_test, rc_test)
        if rc_test != 0:
            raise RuntimeError(f"dbt test failed:\n{out_test}")

        # 5. Export dashboard JSON
        t0 = time.perf_counter()
        export_dashboard_json(duckdb_path=effective_duckdb, output_path=effective_dash)
        durations["export_dashboard"] = round(time.perf_counter() - t0, 4)

        durations["total_pipeline"] = round(time.perf_counter() - pipeline_start, 4)

        # 6. Generate measured quality & baseline report
        metrics = collect_quality_metrics(
            duckdb_path=effective_duckdb,
            stage_durations=durations,
            dbt_test_summary=test_summary,
            status="PASSED",
        )
        json_rep, md_rep = write_quality_reports(metrics, effective_reports)
        logger.info("Pipeline COMPLETED in %.2fs. Reports: %s, %s", durations["total_pipeline"], json_rep, md_rep)
        return 0
    except (OSError, ValueError, RuntimeError, psycopg.Error, duckdb.Error) as exc:
        logger.error("Pipeline FAILED: %s", exc)
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run full OLTP-to-OLAP pipeline.")
    parser.add_argument("--source", choices=["postgres", "csv"], default="postgres")
    parser.add_argument("--use-samples", action="store_true", help="Use synthetic samples in data/samples.")
    parser.add_argument("--data-dir", type=Path, default=None)
    parser.add_argument("--duckdb-path", type=Path, default=None)
    parser.add_argument("--reports-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    return run_pipeline(
        source=args.source,
        use_samples=args.use_samples,
        data_dir=args.data_dir,
        duckdb_path=args.duckdb_path,
        reports_dir=args.reports_dir,
    )


if __name__ == "__main__":
    raise SystemExit(main())
