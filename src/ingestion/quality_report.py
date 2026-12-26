"""Generate measured pipeline performance and data-quality reports."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import duckdb


def collect_quality_metrics(
    duckdb_path: Path,
    stage_durations: dict[str, float],
    dbt_test_summary: dict[str, int],
    status: str,
) -> dict[str, Any]:
    """Query DuckDB across Bronze, Silver, and Gold to collect measured quality metrics."""
    file_size_bytes = duckdb_path.stat().st_size if duckdb_path.is_file() else 0

    with duckdb.connect(str(duckdb_path), read_only=True) as conn:
        layer_counts = {
            "bronze": {
                "customers": conn.execute("SELECT COUNT(*) FROM bronze.customers").fetchone()[0],
                "orders": conn.execute("SELECT COUNT(*) FROM bronze.orders").fetchone()[0],
                "order_items": conn.execute("SELECT COUNT(*) FROM bronze.order_items").fetchone()[0],
                "products": conn.execute("SELECT COUNT(*) FROM bronze.products").fetchone()[0],
                "sellers": conn.execute("SELECT COUNT(*) FROM bronze.sellers").fetchone()[0],
                "payments": conn.execute("SELECT COUNT(*) FROM bronze.payments").fetchone()[0],
                "order_reviews": conn.execute("SELECT COUNT(*) FROM bronze.order_reviews").fetchone()[0],
                "geolocation": conn.execute("SELECT COUNT(*) FROM bronze.geolocation").fetchone()[0],
                "product_category_translation": conn.execute(
                    "SELECT COUNT(*) FROM bronze.product_category_translation"
                ).fetchone()[0],
            },
            "silver": {
                "stg_orders": conn.execute("SELECT COUNT(*) FROM silver.stg_orders").fetchone()[0],
                "stg_order_items": conn.execute("SELECT COUNT(*) FROM silver.stg_order_items").fetchone()[0],
                "stg_geolocation": conn.execute("SELECT COUNT(*) FROM silver.stg_geolocation").fetchone()[0],
                "int_orders_enriched": conn.execute("SELECT COUNT(*) FROM silver.int_orders_enriched").fetchone()[0],
                "int_products_enriched": conn.execute(
                    "SELECT COUNT(*) FROM silver.int_products_enriched"
                ).fetchone()[0],
            },
            "gold": {
                "dim_customer": conn.execute("SELECT COUNT(*) FROM gold.dim_customer").fetchone()[0],
                "dim_product": conn.execute("SELECT COUNT(*) FROM gold.dim_product").fetchone()[0],
                "dim_seller": conn.execute("SELECT COUNT(*) FROM gold.dim_seller").fetchone()[0],
                "dim_date": conn.execute("SELECT COUNT(*) FROM gold.dim_date").fetchone()[0],
                "fct_orders": conn.execute("SELECT COUNT(*) FROM gold.fct_orders").fetchone()[0],
                "fct_order_items": conn.execute("SELECT COUNT(*) FROM gold.fct_order_items").fetchone()[0],
                "fct_payments": conn.execute("SELECT COUNT(*) FROM gold.fct_payments").fetchone()[0],
                "fct_reviews": conn.execute("SELECT COUNT(*) FROM gold.fct_reviews").fetchone()[0],
            },
        }

        null_rates = {
            "orders_delivered_customer_date_null_pct": float(
                conn.execute(
                    "SELECT ROUND(100.0 * AVG(CASE WHEN order_delivered_customer_date IS NULL THEN 1.0 ELSE 0.0 END), 2) FROM silver.stg_orders"
                ).fetchone()[0]
                or 0.0
            ),
            "products_category_null_pct": float(
                conn.execute(
                    "SELECT ROUND(100.0 * AVG(CASE WHEN product_category_name IS NULL THEN 1.0 ELSE 0.0 END), 2) FROM silver.stg_products"
                ).fetchone()[0]
                or 0.0
            ),
            "reviews_comment_message_null_pct": float(
                conn.execute(
                    "SELECT ROUND(100.0 * AVG(CASE WHEN review_comment_message IS NULL THEN 1.0 ELSE 0.0 END), 2) FROM silver.stg_order_reviews"
                ).fetchone()[0]
                or 0.0
            ),
        }

        gold_orders_gmv, gold_orders_pay = conn.execute(
            "SELECT COALESCE(SUM(order_items_gmv), 0)::DOUBLE, COALESCE(SUM(order_payment_value), 0)::DOUBLE FROM gold.fct_orders"
        ).fetchone()
        silver_items_gmv = conn.execute(
            "SELECT COALESCE(SUM(price), 0)::DOUBLE FROM silver.stg_order_items"
        ).fetchone()[0]
        silver_pay = conn.execute(
            "SELECT COALESCE(SUM(payment_value), 0)::DOUBLE FROM silver.stg_payments"
        ).fetchone()[0]

    reconciliation = {
        "orders_row_match": layer_counts["silver"]["stg_orders"] == layer_counts["gold"]["fct_orders"],
        "order_items_row_match": layer_counts["silver"]["stg_order_items"] == layer_counts["gold"]["fct_order_items"],
        "items_gmv_match": round(float(gold_orders_gmv), 2) == round(float(silver_items_gmv), 2),
        "payment_value_match": round(float(gold_orders_pay), 2) == round(float(silver_pay), 2),
    }

    return {
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": status,
        "duckdb_file_size_bytes": file_size_bytes,
        "stage_durations_seconds": stage_durations,
        "dbt_tests": dbt_test_summary,
        "layer_row_counts": layer_counts,
        "null_rates_pct": null_rates,
        "geolocation_dedup_reduction": (
            layer_counts["bronze"]["geolocation"] - layer_counts["silver"]["stg_geolocation"]
        ),
        "reconciliation": reconciliation,
    }


def write_quality_reports(report_data: dict[str, Any], reports_dir: Path) -> tuple[Path, Path]:
    """Write JSON and Markdown quality reports to reports_dir."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    json_path = reports_dir / "pipeline_quality_report.json"
    md_path = reports_dir / "pipeline_quality_report.md"

    json_path.write_text(json.dumps(report_data, indent=2), encoding="utf-8")

    lines = [
        "# Pipeline Quality & Performance Report",
        "",
        f"- **Generated At (UTC):** `{report_data['generated_at']}`",
        f"- **Pipeline Status:** `{report_data['status']}`",
        f"- **DuckDB File Size:** `{report_data['duckdb_file_size_bytes']:,}` bytes",
        "",
        "## Stage Durations (seconds)",
        "",
        "| Stage | Duration (s) |",
        "| :--- | ---: |",
    ]
    for stage, dur in report_data["stage_durations_seconds"].items():
        lines.append(f"| `{stage}` | {dur:.3f} |")

    lines.extend(
        [
            "",
            "## dbt Test Summary",
            "",
            f"- **Passed:** {report_data['dbt_tests'].get('passed', 0)}",
            f"- **Failed:** {report_data['dbt_tests'].get('failed', 0)}",
            "",
            "## Layer Row Counts",
            "",
            "| Layer | Table | Row Count |",
            "| :--- | :--- | ---: |",
        ]
    )
    for layer, tables in report_data["layer_row_counts"].items():
        for tbl, cnt in tables.items():
            lines.append(f"| `{layer}` | `{tbl}` | {cnt:,} |")

    lines.extend(
        [
            "",
            "## Reconciliation Checks (Silver vs Gold)",
            "",
        ]
    )
    for check_name, passed in report_data["reconciliation"].items():
        lines.append(f"- `{check_name}`: **{'PASS' if passed else 'FAIL'}**")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, md_path
