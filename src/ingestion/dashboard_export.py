"""Export Gold layer metrics and breakdowns to static JSON for the BI dashboard."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import duckdb


def build_dashboard_payload(duckdb_path: Path) -> dict[str, Any]:
    """Query DuckDB Gold tables and return a JSON-serializable dashboard payload."""
    with duckdb.connect(str(duckdb_path), read_only=True) as conn:
        kpi_row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_orders,
                COUNT(*) FILTER (WHERE order_status = 'delivered') AS delivered_orders,
                COUNT(*) FILTER (WHERE order_status = 'canceled') AS cancelled_orders,
                COALESCE(SUM(order_items_gmv), 0)::DOUBLE AS total_gmv,
                COALESCE(SUM(order_payment_value), 0)::DOUBLE AS total_payment_value,
                COALESCE(AVG(order_items_gmv), 0)::DOUBLE AS aov,
                AVG(delivery_days)::DOUBLE AS avg_delivery_days,
                AVG(CASE WHEN is_late_delivery IS NOT NULL THEN CASE WHEN is_late_delivery THEN 1.0 ELSE 0.0 END END)::DOUBLE AS late_delivery_rate,
                MIN(order_purchase_timestamp)::VARCHAR AS min_order_ts,
                MAX(order_purchase_timestamp)::VARCHAR AS max_order_ts
            FROM gold.fct_orders
            """
        ).fetchone()

        avg_review = conn.execute("SELECT AVG(review_score)::DOUBLE FROM gold.fct_reviews").fetchone()[0]
        items_sold = conn.execute("SELECT COUNT(*) FROM gold.fct_order_items").fetchone()[0]

        def _query_dicts(sql: str) -> list[dict[str, Any]]:
            cur = conn.execute(sql)
            cols = [desc[0] for desc in cur.description]
            return [dict(zip(cols, row, strict=True)) for row in cur.fetchall()]

        return {
            "metadata": {
                "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "date_range": {
                    "min_order_timestamp": kpi_row[8],
                    "max_order_timestamp": kpi_row[9],
                },
                "source_disclaimer": (
                    "Historical analytical simulation built from the Brazilian E-Commerce "
                    "Public Dataset by Olist (not live production data)."
                ),
            },
            "kpis": {
                "total_orders": int(kpi_row[0]),
                "delivered_orders": int(kpi_row[1]),
                "cancelled_orders": int(kpi_row[2]),
                "items_sold": int(items_sold),
                "total_gmv": round(float(kpi_row[3]), 2),
                "total_payment_value": round(float(kpi_row[4]), 2),
                "aov": round(float(kpi_row[5]), 2),
                "avg_delivery_days": round(float(kpi_row[6]), 2) if kpi_row[6] is not None else None,
                "late_delivery_rate": round(float(kpi_row[7]), 4) if kpi_row[7] is not None else None,
                "avg_review_score": round(float(avg_review), 2) if avg_review is not None else None,
            },
            "monthly_trend": _query_dicts(
                """
                SELECT
                    year_month,
                    order_count,
                    delivered_order_count,
                    cancelled_order_count,
                    gmv::DOUBLE AS gmv,
                    order_payment_value::DOUBLE AS order_payment_value,
                    aov::DOUBLE AS aov,
                    ROUND(COALESCE(late_delivery_rate, 0) * 100, 2) AS late_delivery_rate_pct
                FROM gold.mart_executive_monthly
                ORDER BY year_month
                """
            ),
            "order_status": _query_dicts(
                """
                SELECT
                    order_status,
                    COUNT(*) AS order_count
                FROM gold.fct_orders
                GROUP BY order_status
                ORDER BY order_count DESC
                """
            ),
            "categories": _query_dicts(
                """
                SELECT
                    product_category_name_english AS category,
                    items_sold,
                    order_count,
                    item_gmv::DOUBLE AS item_gmv,
                    has_english_translation
                FROM gold.mart_category_performance
                ORDER BY item_gmv DESC
                LIMIT 15
                """
            ),
            "sellers": _query_dicts(
                """
                SELECT
                    seller_id,
                    seller_city,
                    seller_state,
                    items_sold,
                    order_count,
                    item_gmv::DOUBLE AS item_gmv
                FROM gold.mart_seller_performance
                ORDER BY items_sold DESC, item_gmv DESC
                LIMIT 15
                """
            ),
            "geography": _query_dicts(
                """
                SELECT
                    customer_state,
                    order_count,
                    unique_customer_count,
                    repeat_customer_count,
                    gmv::DOUBLE AS gmv,
                    ROUND(COALESCE(average_delivery_days, 0), 2) AS average_delivery_days,
                    ROUND(COALESCE(late_delivery_rate, 0) * 100, 2) AS late_delivery_rate_pct
                FROM gold.mart_geography_performance
                ORDER BY order_count DESC
                """
            ),
            "payments": _query_dicts(
                """
                SELECT
                    payment_type,
                    payment_record_count,
                    order_count,
                    total_payment_value::DOUBLE AS total_payment_value
                FROM gold.mart_payment_distribution
                ORDER BY total_payment_value DESC
                """
            ),
            "reviews": _query_dicts(
                """
                SELECT
                    review_score,
                    review_count
                FROM gold.mart_review_distribution
                ORDER BY review_score DESC
                """
            ),
            "monthly_category_metrics": _query_dicts(
                """
                SELECT
                    d.year_month,
                    p.product_category_name_english AS category,
                    COUNT(DISTINCT f.order_id) AS order_count,
                    COUNT(*) AS items_sold,
                    SUM(f.item_price)::DOUBLE AS item_gmv,
                    SUM(f.freight_value)::DOUBLE AS freight_value
                FROM gold.fct_order_items AS f
                INNER JOIN gold.dim_product AS p
                    ON f.product_key = p.product_key
                INNER JOIN gold.dim_date AS d
                    ON f.order_date_key = d.date_key
                GROUP BY d.year_month, p.product_category_name_english
                ORDER BY d.year_month, item_gmv DESC
                """
            ),
            "monthly_status_metrics": _query_dicts(
                """
                SELECT
                    d.year_month,
                    f.order_status,
                    COUNT(*) AS order_count
                FROM gold.fct_orders AS f
                INNER JOIN gold.dim_date AS d
                    ON f.order_date_key = d.date_key
                GROUP BY d.year_month, f.order_status
                ORDER BY d.year_month, order_count DESC
                """
            ),
            "category_top_sellers": _query_dicts(
                """
                WITH ranked AS (
                    SELECT
                        p.product_category_name_english AS category,
                        s.seller_id,
                        s.seller_city,
                        s.seller_state,
                        COUNT(*) AS items_sold,
                        SUM(f.item_price)::DOUBLE AS item_gmv,
                        ROW_NUMBER() OVER (
                            PARTITION BY p.product_category_name_english
                            ORDER BY COUNT(*) DESC, SUM(f.item_price) DESC
                        ) AS rn
                    FROM gold.fct_order_items AS f
                    INNER JOIN gold.dim_product AS p
                        ON f.product_key = p.product_key
                    INNER JOIN gold.dim_seller AS s
                        ON f.seller_key = s.seller_key
                    GROUP BY
                        p.product_category_name_english,
                        s.seller_id,
                        s.seller_city,
                        s.seller_state
                )
                SELECT
                    category,
                    seller_id,
                    seller_city,
                    seller_state,
                    items_sold,
                    item_gmv
                FROM ranked
                WHERE rn <= 5
                ORDER BY category, items_sold DESC, item_gmv DESC
                """
            ),
        }


def export_dashboard_json(duckdb_path: Path, output_path: Path) -> Path:
    """Write the dashboard JSON payload to output_path."""
    payload = build_dashboard_payload(duckdb_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path
