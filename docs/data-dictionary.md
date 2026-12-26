# Data Dictionary

## Source Dataset Attribution & Caveat

- **Dataset:** Brazilian E-Commerce Public Dataset by Olist
- **Source:** https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- **Important Caveat:** The public CSV files are analytical extracts, not a live copy of Olist's internal OLTP database. `source_oltp` in PostgreSQL is a reconstructed OLTP-style simulation for portfolio engineering.

---

## `source_oltp` Entities (PostgreSQL)

| Entity / Table | Grain | Primary Key Candidate | Known Source-Quality Limitations |
| :--- | :--- | :--- | :--- |
| `source_oltp.customers` | One row per order-level `customer_id` | `customer_id` | `customer_id` is generated per order; `customer_unique_id` identifies repeat buyers across orders. |
| `source_oltp.orders` | One row per order | `order_id` | Non-delivered orders have null delivery timestamps; rare timestamp ordering anomalies exist. |
| `source_oltp.order_items` | One row per item line within an order | `(order_id, order_item_id)` | `order_item_id` is a sequential integer per order, not a globally unique item surrogate. |
| `source_oltp.products` | One row per product | `product_id` | Source columns contain typos (`product_name_lenght`, `product_description_lenght`); some categories are null or missing from translation. |
| `source_oltp.sellers` | One row per seller | `seller_id` | City/state names may have inconsistent casing or diacritics. |
| `source_oltp.payments` | One row per payment installment/method record on an order | `(order_id, payment_sequential)` | Orders can have multiple payment records (e.g., voucher + credit card). |
| `source_oltp.order_reviews` | One row per `(review_id, order_id)` | None enforced (indexed `(review_id, order_id)`) | In the public dataset, `review_id` can appear across multiple orders; strict PK on `review_id` alone would reject valid rows. |
| `source_oltp.geolocation` | One row per zip-prefix coordinate sample | None | Contains many duplicate rows per `geolocation_zip_code_prefix` and outlier coordinates. |
| `source_oltp.product_category_translation` | One row per Portuguese category name | `product_category_name` | Does not cover 100% of `products.product_category_name` values. |
