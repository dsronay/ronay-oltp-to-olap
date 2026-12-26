# Source-to-Target Mapping

## Layer Lineage Overview

| Source (`source_oltp.*`) | Bronze (`bronze.*`) | Silver (`silver.*`) | Gold (`gold.*`) | Key Transformations |
| :--- | :--- | :--- | :--- | :--- |
| `customers` | `customers` | `stg_customers` | `dim_customer` | Trim strings, lowercase city, uppercase state, join `stg_geolocation`, deterministic `md5(customer_id)` key. |
| `orders` | `orders` | `stg_orders`, `int_orders_enriched` | `fct_orders` | Parse 5 timestamp columns (`try_cast`), compute `delivery_days`, `estimated_delivery_days`, `is_late_delivery`, aggregate item/payment/review metrics at `order_id` grain. |
| `order_items` | `order_items` | `stg_order_items` | `fct_order_items` | Cast `price` and `freight_value` to `DECIMAL(12,2)`, compute `item_gross_value`, link `customer_key`, `product_key`, `seller_key`, `order_date_key`. |
| `products` + `product_category_translation` | `products`, `product_category_translation` | `stg_products`, `stg_product_category_translation`, `int_products_enriched` | `dim_product` | Fix Olist typos (`product_name_lenght` -> `product_name_length`), left-join English translations with fallback to Portuguese/`uncategorized`. |
| `sellers` | `sellers` | `stg_sellers` | `dim_seller` | Normalize city/state casing, join `stg_geolocation`, deterministic `md5(seller_id)` key. |
| `payments` | `payments` | `stg_payments` | `fct_payments` | Cast `payment_sequential`, `payment_installments`, `payment_value`, link `customer_key` and `order_date_key`. |
| `order_reviews` | `order_reviews` | `stg_order_reviews` | `fct_reviews` | Cast `review_score` (`1..5`), parse timestamps, derive `has_comment_title` / `has_comment_message`. |
| `geolocation` | `geolocation` | `stg_geolocation` | Enriches `dim_customer` / `dim_seller` | Deterministic deduplication by `geolocation_zip_code_prefix` (`AVG(lat)`, `AVG(lng)`). |
