# Dimensional Model (Gold Layer)

## Star Schema Overview

```mermaid
erDiagram
    dim_customer ||--o{ fct_orders : places
    dim_date ||--o{ fct_orders : ordered_on
    dim_customer ||--o{ fct_order_items : orders
    dim_product ||--o{ fct_order_items : includes
    dim_seller ||--o{ fct_order_items : fulfills
    dim_date ||--o{ fct_order_items : purchased_on
    dim_customer ||--o{ fct_payments : pays
    dim_date ||--o{ fct_payments : paid_on
    dim_customer ||--o{ fct_reviews : reviews
    dim_date ||--o{ fct_reviews : reviewed_on
```

## Fact & Dimension Grain

| Table (`gold.*`) | Type | Grain | Surrogate Key | Natural Key(s) |
| :--- | :--- | :--- | :--- | :--- |
| `dim_customer` | Dimension | One row per `customer_id` | `customer_key` | `customer_id`, `customer_unique_id` |
| `dim_product` | Dimension | One row per `product_id` | `product_key` | `product_id` |
| `dim_seller` | Dimension | One row per `seller_id` | `seller_key` | `seller_id` |
| `dim_date` | Dimension | One row per calendar day (`2016-01-01`–`2026-12-31`) | `date_key` | `date_day` |
| `fct_orders` | Fact | One row per `order_id` | `order_key` | `order_id` |
| `fct_order_items` | Fact | One row per `(order_id, order_item_id)` | `order_item_key` | `(order_id, order_item_id)` |
| `fct_payments` | Fact | One row per `(order_id, payment_sequential)` | `payment_key` | `(order_id, payment_sequential)` |
| `fct_reviews` | Fact | One row per `(review_id, order_id)` | `review_key` | `(review_id, order_id)` |

## Design Rules

- Surrogate keys are generated deterministically using `md5(...)` (and `YYYYMMDD` integer for `dim_date`).
- Order-level and item-level measures are separated into `fct_orders` and `fct_order_items` so aggregations never double-count.
- All `dim_*` and `fct_*` tables are built as full-refresh tables in DuckDB schema `gold`.
