"""Integration tests for OLAP queries and BI dashboard KPI validation."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb

from ingestion.config import get_project_root, load_settings
from ingestion.dashboard_export import export_dashboard_json


def test_olap_business_questions_sql_executes() -> None:
    settings = load_settings()
    if not settings.duckdb_path.is_file():
        return

    sql_path = get_project_root() / "sql" / "olap" / "business_questions.sql"
    statements = [s.strip() for s in sql_path.read_text(encoding="utf-8").split(";") if s.strip()]
    assert len(statements) == 10

    with duckdb.connect(str(settings.duckdb_path), read_only=True) as conn:
        for stmt in statements:
            rows = conn.execute(stmt).fetchall()
            assert len(rows) > 0


def test_dashboard_export_reconciles_with_gold_kpis(tmp_path: Path) -> None:
    settings = load_settings()
    if not settings.duckdb_path.is_file():
        return

    out_path = tmp_path / "dashboard_data.json"
    export_dashboard_json(duckdb_path=settings.duckdb_path, output_path=out_path)
    payload = json.loads(out_path.read_text(encoding="utf-8"))

    with duckdb.connect(str(settings.duckdb_path), read_only=True) as conn:
        orders, gmv, pay = conn.execute(
            "SELECT COUNT(*), SUM(order_items_gmv)::DOUBLE, SUM(order_payment_value)::DOUBLE FROM gold.fct_orders"
        ).fetchone()
        items = conn.execute("SELECT COUNT(*) FROM gold.fct_order_items").fetchone()[0]

    assert payload["kpis"]["total_orders"] == orders
    assert payload["kpis"]["items_sold"] == items
    assert payload["kpis"]["total_gmv"] == round(gmv, 2)
    assert payload["kpis"]["total_payment_value"] == round(pay, 2)
    assert sum(r["items_sold"] for r in payload["monthly_category_metrics"]) == items
    assert sum(r["order_count"] for r in payload["monthly_status_metrics"]) == orders
    assert len(payload["category_top_sellers"]) > 0
