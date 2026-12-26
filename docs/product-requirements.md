# Product Requirements

## Product Overview

- **Name:** End-to-End Data Warehouse Engineering: From OLTP to OLAP
- **Goal:** Build a reproducible, local-first e-commerce analytics platform demonstrating relational OLTP source modeling, idempotent ingestion, Medallion transformations (Bronze/Silver/Gold), dimensional modeling, automated data quality testing, and BI-ready analytics.
- **Data Policy:** Public or synthetic data only (Brazilian E-Commerce Public Dataset by Olist). No confidential employer, government, or client data.

## MVP Scope (P0)

1. Dataset CSV schema validation and reproducible PostgreSQL `source_oltp` schema.
2. Idempotent extraction from PostgreSQL to DuckDB `bronze` with ingestion metadata (`ingested_at`, `source_file`, `batch_id`).
3. `dbt-duckdb` Silver layer (`stg_*`, `int_*`) for type normalization, typo fixes, deterministic deduplication, and relationship validation.
4. Gold dimensional model (`dim_*`, `fct_*`) with documented grain and Silver-to-Gold reconciliation.
5. 10 representative OLAP queries, BI metrics marts, and a 4-page static BI dashboard ready for Cloudflare Pages.
6. Single-command pipeline runner, automated quality report, unit/integration/reconciliation tests, and GitHub Actions CI.
