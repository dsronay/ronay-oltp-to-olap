"""Bronze layer ingestion into DuckDB from PostgreSQL source_oltp or CSV."""

from __future__ import annotations

import csv
import logging
import tempfile
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import psycopg

from ingestion.config import Settings
from ingestion.validators import EntitySpec, load_dataset_specs, validate_dataset


@dataclass(frozen=True)
class BronzeLoadResult:
    """Row count and timing metrics for one Bronze table load."""

    table: str
    source_rows: int
    bronze_rows: int
    batch_id: str
    duration_seconds: float

    @property
    def matched(self) -> bool:
        return self.source_rows == self.bronze_rows


def generate_batch_id(now: datetime | None = None) -> str:
    """Generate a deterministic-format UTC batch identifier."""
    ts = now or datetime.now(UTC)
    return f"batch_{ts.strftime('%Y%m%dT%H%M%SZ')}"


def _load_csv_file_into_bronze(
    duck_conn: duckdb.DuckDBPyConnection,
    spec: EntitySpec,
    csv_path: Path,
    source_label: str,
    batch_id: str,
    ingested_at: datetime,
) -> tuple[int, int]:
    """Load a CSV file into bronze.<table> with ingestion metadata."""
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        source_rows = sum(1 for _ in reader)

    col_select = ", ".join(f'"{c}"' for c in spec.columns)
    duck_conn.execute(
        f"""
        CREATE OR REPLACE TABLE bronze.{spec.table} AS
        SELECT
            {col_select},
            CAST(? AS TIMESTAMPTZ) AS ingested_at,
            CAST(? AS VARCHAR) AS source_file,
            CAST(? AS VARCHAR) AS batch_id
        FROM read_csv_auto(?, header=true, all_varchar=true, delim=',', quote='"', escape='"')
        """,
        [ingested_at, source_label, batch_id, str(csv_path)],
    )
    bronze_rows = int(duck_conn.execute(f"SELECT COUNT(*) FROM bronze.{spec.table}").fetchone()[0])
    return source_rows, bronze_rows


def extract_postgres_to_bronze(
    settings: Settings,
    batch_id: str | None = None,
    logger: logging.Logger | None = None,
) -> list[BronzeLoadResult]:
    """Extract all source_oltp tables from PostgreSQL into DuckDB bronze schema."""
    log = logger or logging.getLogger("ronay_oltp_to_olap")
    schema, specs = load_dataset_specs()
    effective_batch = batch_id or generate_batch_id()
    ingested_at = datetime.now(UTC)

    settings.duckdb_path.parent.mkdir(parents=True, exist_ok=True)
    results: list[BronzeLoadResult] = []

    log.info("Extracting %s -> DuckDB bronze (%s)", settings.postgres_safe_summary, settings.duckdb_path)
    with (
        psycopg.connect(settings.postgres_dsn) as pg_conn,
        duckdb.connect(str(settings.duckdb_path)) as duck_conn,
        tempfile.TemporaryDirectory() as tmp_dir,
    ):
        duck_conn.execute("CREATE SCHEMA IF NOT EXISTS bronze")
        for spec in specs:
            start = time.perf_counter()
            tmp_csv = Path(tmp_dir) / spec.filename
            cols = ", ".join(spec.columns)
            copy_out = f"COPY {schema}.{spec.table} ({cols}) TO STDOUT WITH (FORMAT csv, HEADER true)"

            with pg_conn.cursor() as cur:
                cur.execute(f"SELECT COUNT(*) FROM {schema}.{spec.table}")
                pg_rows = int(cur.fetchone()[0])
                with tmp_csv.open("wb") as out_handle, cur.copy(copy_out) as copy:
                    for data in copy:
                        out_handle.write(data)

            _, bronze_rows = _load_csv_file_into_bronze(
                duck_conn=duck_conn,
                spec=spec,
                csv_path=tmp_csv,
                source_label=f"{schema}.{spec.table}",
                batch_id=effective_batch,
                ingested_at=ingested_at,
            )
            if pg_rows != bronze_rows:
                raise RuntimeError(
                    f"Bronze row mismatch for {spec.table}: postgres={pg_rows}, bronze={bronze_rows}"
                )

            duration = round(time.perf_counter() - start, 4)
            log.info(
                "Extracted bronze.%-30s rows=%-8d batch=%s duration=%.3fs",
                spec.table,
                bronze_rows,
                effective_batch,
                duration,
            )
            results.append(
                BronzeLoadResult(
                    table=f"bronze.{spec.table}",
                    source_rows=pg_rows,
                    bronze_rows=bronze_rows,
                    batch_id=effective_batch,
                    duration_seconds=duration,
                )
            )
    return results


def load_csv_to_bronze(
    data_dir: Path,
    duckdb_path: Path,
    batch_id: str | None = None,
    logger: logging.Logger | None = None,
) -> list[BronzeLoadResult]:
    """Load validated CSV files directly into DuckDB bronze schema (for local/CI testing)."""
    log = logger or logging.getLogger("ronay_oltp_to_olap")
    report = validate_dataset(data_dir)
    if not report.is_valid:
        failed = [r.entity for r in report.results if not r.is_valid]
        raise ValueError(f"Dataset validation failed for entities: {failed}")

    _, specs = load_dataset_specs()
    effective_batch = batch_id or generate_batch_id()
    ingested_at = datetime.now(UTC)

    duckdb_path.parent.mkdir(parents=True, exist_ok=True)
    results: list[BronzeLoadResult] = []

    with duckdb.connect(str(duckdb_path)) as duck_conn:
        duck_conn.execute("CREATE SCHEMA IF NOT EXISTS bronze")
        for spec in specs:
            start = time.perf_counter()
            csv_path = data_dir / spec.filename
            source_rows, bronze_rows = _load_csv_file_into_bronze(
                duck_conn=duck_conn,
                spec=spec,
                csv_path=csv_path,
                source_label=spec.filename,
                batch_id=effective_batch,
                ingested_at=ingested_at,
            )
            if source_rows != bronze_rows:
                raise RuntimeError(
                    f"Bronze row mismatch for {spec.table}: csv={source_rows}, bronze={bronze_rows}"
                )
            duration = round(time.perf_counter() - start, 4)
            log.info(
                "Loaded bronze.%-33s rows=%-8d batch=%s duration=%.3fs",
                spec.table,
                bronze_rows,
                effective_batch,
                duration,
            )
            results.append(
                BronzeLoadResult(
                    table=f"bronze.{spec.table}",
                    source_rows=source_rows,
                    bronze_rows=bronze_rows,
                    batch_id=effective_batch,
                    duration_seconds=duration,
                )
            )
    return results
