"""Unit tests for dataset validation and PostgreSQL loader helpers."""

from __future__ import annotations

from pathlib import Path

from ingestion.config import get_project_root
from ingestion.loaders import build_copy_sql
from ingestion.validators import load_dataset_specs, validate_dataset
from scripts.validate_dataset import main as validate_cli_main


def test_load_dataset_specs_contains_all_nine_entities() -> None:
    schema, specs = load_dataset_specs()
    assert schema == "source_oltp"
    assert len(specs) == 9
    names = {s.name for s in specs}
    assert names == {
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


def test_validate_samples_dataset_passes() -> None:
    samples_dir = get_project_root() / "data" / "samples"
    report = validate_dataset(samples_dir)
    assert report.is_valid
    assert len(report.results) == 9
    assert report.total_rows > 0


def test_validate_dataset_detects_missing_file_and_missing_column(tmp_path: Path) -> None:
    # Create only one CSV with a missing required column
    bad_csv = tmp_path / "olist_customers_dataset.csv"
    bad_csv.write_text("customer_id,customer_unique_id\nc1,u1\n", encoding="utf-8")

    report = validate_dataset(tmp_path)
    assert not report.is_valid

    cust_res = next(r for r in report.results if r.entity == "customers")
    assert cust_res.exists
    assert not cust_res.is_valid
    assert "customer_state" in cust_res.missing_columns

    orders_res = next(r for r in report.results if r.entity == "orders")
    assert not orders_res.exists
    assert not orders_res.is_valid


def test_validate_cli_with_use_samples_returns_zero() -> None:
    assert validate_cli_main(["--use-samples"]) == 0


def test_build_copy_sql_quotes_columns_and_handles_nulls() -> None:
    schema, specs = load_dataset_specs()
    orders_spec = next(s for s in specs if s.name == "orders")
    sql = build_copy_sql(schema, orders_spec)
    assert sql.startswith("COPY source_oltp.orders (order_id, customer_id,")
    assert "FORMAT csv, HEADER true, NULL ''" in sql
