"""Tests for Task 3 Bronze ingestion, metadata, and idempotency."""

from __future__ import annotations

from pathlib import Path

import duckdb

from ingestion.bronze import generate_batch_id, load_csv_to_bronze
from ingestion.config import get_project_root
from scripts.extract_to_bronze import main as bronze_cli_main


def test_load_csv_to_bronze_creates_all_tables_with_metadata(tmp_path: Path) -> None:
    samples_dir = get_project_root() / "data" / "samples"
    duckdb_path = tmp_path / "test_bronze.duckdb"

    results = load_csv_to_bronze(data_dir=samples_dir, duckdb_path=duckdb_path, batch_id="batch_test_01")
    assert len(results) == 9
    assert all(r.matched for r in results)

    with duckdb.connect(str(duckdb_path)) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'bronze'"
            ).fetchall()
        }
        assert tables == {
            "customers",
            "orders",
            "order_items",
            "products",
            "sellers",
            "payments",
            "order_reviews",
            "geolocation",
            "product_category_translation",
        }

        orders_cols = [
            row[0]
            for row in conn.execute("DESCRIBE bronze.orders").fetchall()
        ]
        assert "ingested_at" in orders_cols
        assert "source_file" in orders_cols
        assert "batch_id" in orders_cols

        sample_meta = conn.execute(
            "SELECT DISTINCT source_file, batch_id FROM bronze.orders"
        ).fetchall()
        assert sample_meta == [("olist_orders_dataset.csv", "batch_test_01")]


def test_bronze_rerun_is_idempotent(tmp_path: Path) -> None:
    samples_dir = get_project_root() / "data" / "samples"
    duckdb_path = tmp_path / "idempotent.duckdb"

    first = load_csv_to_bronze(data_dir=samples_dir, duckdb_path=duckdb_path, batch_id="batch_1")
    second = load_csv_to_bronze(data_dir=samples_dir, duckdb_path=duckdb_path, batch_id="batch_2")

    assert [r.bronze_rows for r in first] == [r.bronze_rows for r in second]

    with duckdb.connect(str(duckdb_path)) as conn:
        batches = conn.execute("SELECT DISTINCT batch_id FROM bronze.orders").fetchall()
        assert batches == [("batch_2",)]


def test_extract_to_bronze_cli_samples(tmp_path: Path) -> None:
    duckdb_path = tmp_path / "cli_bronze.duckdb"
    exit_code = bronze_cli_main(["--use-samples", "--duckdb-path", str(duckdb_path)])
    assert exit_code == 0
    assert duckdb_path.is_file()


def test_generate_batch_id_format() -> None:
    bid = generate_batch_id()
    assert bid.startswith("batch_")
    assert bid.endswith("Z")
