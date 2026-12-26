-- Indexes for source_oltp query and extraction performance.

CREATE INDEX IF NOT EXISTS idx_orders_customer_id
    ON source_oltp.orders (customer_id);

CREATE INDEX IF NOT EXISTS idx_orders_purchase_ts
    ON source_oltp.orders (order_purchase_timestamp);

CREATE INDEX IF NOT EXISTS idx_order_items_product_id
    ON source_oltp.order_items (product_id);

CREATE INDEX IF NOT EXISTS idx_order_items_seller_id
    ON source_oltp.order_items (seller_id);

CREATE INDEX IF NOT EXISTS idx_order_reviews_review_order
    ON source_oltp.order_reviews (review_id, order_id);

CREATE INDEX IF NOT EXISTS idx_order_reviews_order_id
    ON source_oltp.order_reviews (order_id);

CREATE INDEX IF NOT EXISTS idx_geolocation_zip_prefix
    ON source_oltp.geolocation (geolocation_zip_code_prefix);
