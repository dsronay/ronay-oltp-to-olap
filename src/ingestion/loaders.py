"""Idempotent PostgreSQL source_oltp loader."""

from __future__ import annotations

import csv
import logging
import time
from dataclasses import dataclass
from pathlib import Path

import psycopg

from ingestion.config import Settings, get_project_root
from ingestion.validators import EntitySpec, load_dataset_specs, validate_dataset


@dataclass(frozen=True)
class TableLoadResult:
    """Row count and timing metrics for one loaded PostgreSQL table."""

    table: str
    csv_rows: int
    db_rows: int
    duration_seconds: float

    @property
    def matched(self) -> bool:
        return self.csv_rows == self.db_rows


def build_copy_sql(schema: str, spec: EntitySpec) -> str:
    """Build a parameterized PostgreSQL COPY FROM STDIN statement."""
    cols = ", ".join(spec.columns)
    return f"COPY {schema}.{spec.table} ({cols}) FROM STDIN WITH (FORMAT csv, HEADER true, NULL '')"


def apply_ddl(conn: psycopg.Connection, sql_dir: Path | None = None) -> None:
    """Execute source_oltp schema and index DDL scripts idempotently."""
    base = sql_dir if sql_dir is not None else get_project_root() / "sql" / "source_oltp"
    for filename in ("schema.sql", "indexes.sql"):
        ddl_path = base / filename
        ddl_sql = ddl_path.read_text(encoding="utf-8")
        with conn.cursor() as cur:
            cur.execute(ddl_sql)


def load_entity_csv(
    conn: psycopg.Connection,
    schema: str,
    spec: EntitySpec,
    data_dir: Path,
) -> TableLoadResult:
    """Truncate and reload a single entity CSV into PostgreSQL inside a transaction."""
    csv_path = data_dir / spec.filename
    start = time.perf_counter()

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        csv_rows = sum(1 for _ in reader)

    copy_sql = build_copy_sql(schema, spec)
    with conn.cursor() as cur:
        cur.execute(f"TRUNCATE TABLE {schema}.{spec.table} RESTART IDENTITY")
        with csv_path.open("rb") as handle, cur.copy(copy_sql) as copy:
            while chunk := handle.read(65536):
                copy.write(chunk)
        cur.execute(f"SELECT COUNT(*) FROM {schema}.{spec.table}")
        db_rows = int(cur.fetchone()[0])

    duration = round(time.perf_counter() - start, 4)
    return TableLoadResult(
        table=f"{schema}.{spec.table}",
        csv_rows=csv_rows,
        db_rows=db_rows,
        duration_seconds=duration,
    )


def load_all_to_postgres(
    settings: Settings,
    data_dir: Path,
    logger: logging.Logger | None = None,
) -> list[TableLoadResult]:
    """Validate CSVs, apply DDL, and idempotently load all entities to PostgreSQL."""
    log = logger or logging.getLogger("ronay_oltp_to_olap")
    report = validate_dataset(data_dir)
    if not report.is_valid:
        failed = [r.entity for r in report.results if not r.is_valid]
        raise ValueError(f"Dataset validation failed for entities: {failed}")

    schema, specs = load_dataset_specs()
    results: list[TableLoadResult] = []

    log.info("Connecting to PostgreSQL: %s", settings.postgres_safe_summary)
    with psycopg.connect(settings.postgres_dsn) as conn:
        apply_ddl(conn)
        for spec in specs:
            res = load_entity_csv(conn, schema, spec, data_dir)
            if not res.matched:
                raise RuntimeError(
                    f"Row count mismatch for {res.table}: csv={res.csv_rows}, db={res.db_rows}"
                )
            log.info(
                "Loaded %-42s rows=%-8d duration=%.3fs",
                res.table,
                res.db_rows,
                res.duration_seconds,
            )
            results.append(res)
        conn.commit()

    return results
