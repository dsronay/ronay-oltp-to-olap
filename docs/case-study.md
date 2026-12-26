# End-to-End Data Warehouse: From OLTP to OLAP

**Subtitle:** Designing a reproducible analytics platform using PostgreSQL, Python, dbt, and DuckDB.

## 1. Overview & Business Problem

E-commerce analytics teams need trusted, consistent answers to core questions—monthly GMV, order fulfillment status, average order value (AOV), seller volume, and delivery delays—without querying operational tables directly or risking double-counted joins across orders, items, and payments.

## 2. The Challenge

Public e-commerce extracts (such as the Brazilian E-Commerce Public Dataset by Olist) exhibit real-world data engineering challenges:
- Mixed grains (order headers, line items, multi-method payments, reviews, and many-to-one zip-code geolocation samples).
- Imperfect source keys (`review_id` appearing across multiple orders, untranslated product categories, and source column typos such as `product_name_lenght`).
- Risk of silent row drops or fan-out inflation if joined naively.

## 3. Architecture & Technology Choices

- **PostgreSQL (`source_oltp`)**: Reconstructs an operational-style relational source in Docker so ingestion is realistic and reproducible.
- **Python 3.11 (`src/ingestion/`)**: Explicit CSV schema validation, idempotent `COPY` loading, and Bronze extraction.
- **DuckDB (`bronze`, `silver`, `gold`)**: Lightweight, zero-server analytical warehouse with fast local OLAP execution.
- **dbt Core + `dbt-duckdb`**: Modular SQL transformations, explicit lineage, schema tests, and Silver-to-Gold reconciliation tests.
- **Static BI Dashboard (`dashboard/`)**: Exports Gold marts to JSON for a 4-page executive UI deployable to Cloudflare Pages (Free).

## 4. Pipeline: Ingestion, Bronze, Silver, Gold

1. **Validate & Load Source OLTP**: `validate_dataset.py` checks file presence and required columns; `load_postgres.py` truncates and bulk-loads via `COPY`.
2. **Bronze**: Extracts `source_oltp` into DuckDB `bronze.*` with `ingested_at`, `source_file`, and `batch_id` via full-refresh idempotency.
3. **Silver**: Standardizes types/timestamps, fixes source column typos, deduplicates `geolocation` deterministically by zip prefix, and preserves untranslated products.
4. **Gold**: Separates facts by grain (`fct_orders`, `fct_order_items`, `fct_payments`, `fct_reviews`) and builds conformed dimensions (`dim_customer`, `dim_product`, `dim_seller`, `dim_date`).

## 5. Data Quality & Reconciliation

- **89 dbt data tests** (`not_null`, `unique`, `relationships`, `accepted_values`, non-negative payments, `1..5` review scores, delivered order timestamp checks, and Silver-to-Gold reconciliation).
- **Automated Quality Report**: `scripts/run_pipeline.py` outputs measured row counts, null rates, stage durations, and reconciliation status to `reports/pipeline_quality_report.md`.

## 6. Measured Baseline Results (Synthetic Sample Verification)

On the verified 9-entity synthetic sample run (`scripts/run_pipeline.py --use-samples --source postgres`):
- **Total Pipeline Duration:** `19.391s` (`load_postgres`: `0.161s`, `extract_bronze`: `0.266s`, `dbt_run`: `10.443s`, `dbt_test`: `8.452s`, `export_dashboard`: `0.060s`).
- **dbt Tests:** `89` passed, `0` failed.
- **Reconciliation:** `orders_row_match`, `order_items_row_match`, `items_gmv_match`, and `payment_value_match` all `PASS`.

## 7. Limitations & Next Steps

- `source_oltp` is a reconstructed simulation from a historical public dataset, not Olist's live production database.
- Next steps (P1): Download full Kaggle Olist CSVs into `data/raw/` to capture full-scale performance baselines, add incremental watermark ingestion, and publish the `dashboard/` static site to Cloudflare Pages.
