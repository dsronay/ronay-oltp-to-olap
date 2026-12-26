"""Reconciliation tests verifying Silver-to-Gold consistency in DuckDB."""

from __future__ import annotations

import duckdb

from ingestion.config import load_settings


def test_gold_facts_reconcile_with_silver() -> None:
    settings = load_settings()
    if not settings.duckdb_path.is_file():
        return

    with duckdb.connect(str(settings.duckdb_path), read_only=True) as conn:
        gold_orders, gold_gmv, gold_pay = conn.execute(
            "SELECT COUNT(*), SUM(order_items_gmv), SUM(order_payment_value) FROM gold.fct_orders"
        ).fetchone()
        silver_orders = conn.execute("SELECT COUNT(*) FROM silver.stg_orders").fetchone()[0]
        silver_gmv = conn.execute("SELECT SUM(price) FROM silver.stg_order_items").fetchone()[0]
        silver_pay = conn.execute("SELECT SUM(payment_value) FROM silver.stg_payments").fetchone()[0]

        assert gold_orders == silver_orders
        assert gold_gmv == silver_gmv
        assert gold_pay == silver_pay
