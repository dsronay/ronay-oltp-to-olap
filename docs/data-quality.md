# Data Quality & Testing

## Testing Layers

1. **Python Unit Tests (`tests/unit/`)**: Configuration, CSV schema/column validation, PostgreSQL `COPY` SQL builder, Bronze metadata & idempotency.
2. **dbt Schema & Custom SQL Tests (`warehouse/models/**/schema.yml`, `warehouse/tests/`)**:
   - `not_null`, `unique`, `relationships`, `accepted_values`
   - `assert_non_negative_payment_value.sql`
   - `assert_valid_review_score_range.sql`
   - `assert_delivered_orders_have_delivery_ts.sql`
   - `reconcile_gold_orders_vs_silver.sql` & `reconcile_gold_order_items_vs_silver.sql`
3. **Reconciliation & Integration Tests (`tests/reconciliation/`, `tests/integration/`)**:
   - Silver-to-Gold row count and GMV/payment sum reconciliation.
   - 10 OLAP business questions execution and BI JSON KPI validation.
   - Full end-to-end `scripts/run_pipeline.py` execution.

## Automated Quality Report

Every successful run of `scripts/run_pipeline.py` writes measured metrics to:
- `reports/pipeline_quality_report.json`
- `reports/pipeline_quality_report.md`

Failures in dataset validation, PostgreSQL load, Bronze row-count matching, `dbt run`, or `dbt test` halt the pipeline with a non-zero exit code rather than silently dropping records.

## Known Source Anomalies (Olist Public Dataset)

- **`assert_delivered_orders_have_delivery_ts` (`WARN`, 8 rows):** In the full Olist dataset (`99,441` orders), 8 orders have `order_status = 'delivered'` with a null `order_delivered_customer_date`. The test is configured with `severity='warn'` so the anomaly remains visible without dropping valid orders or blocking downstream marts.

