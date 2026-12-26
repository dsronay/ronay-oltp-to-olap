# Pipeline Quality & Performance Report

- **Generated At (UTC):** `2026-12-26T07:50:22Z`
- **Pipeline Status:** `PASSED`
- **DuckDB File Size:** `192,950,272` bytes

## Stage Durations (seconds)

| Stage | Duration (s) |
| :--- | ---: |
| `validate_dataset` | 1.564 |
| `load_postgres` | 12.773 |
| `extract_bronze` | 20.088 |
| `dbt_run` | 19.209 |
| `dbt_test` | 10.567 |
| `export_dashboard` | 0.065 |
| `total_pipeline` | 64.266 |

## dbt Test Summary

- **Passed:** 88
- **Failed:** 0

## Layer Row Counts

| Layer | Table | Row Count |
| :--- | :--- | ---: |
| `bronze` | `customers` | 99,441 |
| `bronze` | `orders` | 99,441 |
| `bronze` | `order_items` | 112,650 |
| `bronze` | `products` | 32,951 |
| `bronze` | `sellers` | 3,095 |
| `bronze` | `payments` | 103,886 |
| `bronze` | `order_reviews` | 99,224 |
| `bronze` | `geolocation` | 1,000,163 |
| `bronze` | `product_category_translation` | 71 |
| `silver` | `stg_orders` | 99,441 |
| `silver` | `stg_order_items` | 112,650 |
| `silver` | `stg_geolocation` | 19,015 |
| `silver` | `int_orders_enriched` | 99,441 |
| `silver` | `int_products_enriched` | 32,951 |
| `gold` | `dim_customer` | 99,441 |
| `gold` | `dim_product` | 32,951 |
| `gold` | `dim_seller` | 3,095 |
| `gold` | `dim_date` | 4,018 |
| `gold` | `fct_orders` | 99,441 |
| `gold` | `fct_order_items` | 112,650 |
| `gold` | `fct_payments` | 103,886 |
| `gold` | `fct_reviews` | 99,224 |

## Reconciliation Checks (Silver vs Gold)

- `orders_row_match`: **PASS**
- `order_items_row_match`: **PASS**
- `items_gmv_match`: **PASS**
- `payment_value_match`: **PASS**
