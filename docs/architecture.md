# Architecture

## High-Level Data Flow

```text
Public Olist CSV Dataset (data/raw/ or data/samples/)
         |
         v  [Python: validate_dataset.py -> load_postgres.py]
PostgreSQL (source_oltp)
         |
         v  [Python: extract_to_bronze.py (Task 3)]
DuckDB Bronze Layer (bronze.* + ingestion metadata)
         |
         v  [dbt-duckdb: stg_* & int_* (Task 4)]
DuckDB Silver Layer (silver.*)
         |
         v  [dbt-duckdb: dim_* & fct_* (Task 5)]
DuckDB Gold Layer (gold.*)
         |
         +---> OLAP SQL Queries & BI Dashboard (Task 6)
```

## Source OLTP Entity-Relationship Diagram (`source_oltp`)

```mermaid
erDiagram
    customers ||--o{ orders : places
    orders ||--|{ order_items : contains
    orders ||--o{ payments : paid_by
    orders ||--o{ order_reviews : reviewed_in
    products ||--o{ order_items : ordered_as
    sellers ||--o{ order_items : fulfills
    product_category_translation ||--o{ products : translates

    customers {
        varchar customer_id PK
        varchar customer_unique_id
        varchar customer_zip_code_prefix
        varchar customer_city
        varchar customer_state
    }
    orders {
        varchar order_id PK
        varchar customer_id FK
        varchar order_status
        timestamp order_purchase_timestamp
        timestamp order_delivered_customer_date
        timestamp order_estimated_delivery_date
    }
    order_items {
        varchar order_id PK
        integer order_item_id PK
        varchar product_id FK
        varchar seller_id FK
        numeric price
        numeric freight_value
    }
    products {
        varchar product_id PK
        varchar product_category_name
    }
    sellers {
        varchar seller_id PK
        varchar seller_zip_code_prefix
        varchar seller_city
        varchar seller_state
    }
    payments {
        varchar order_id PK
        integer payment_sequential PK
        varchar payment_type
        numeric payment_value
    }
    order_reviews {
        varchar review_id
        varchar order_id
        integer review_score
    }
    product_category_translation {
        varchar product_category_name PK
        varchar product_category_name_english
    }
    geolocation {
        varchar geolocation_zip_code_prefix
        double geolocation_lat
        double geolocation_lng
        varchar geolocation_city
        varchar geolocation_state
    }
```
