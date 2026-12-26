-- Representative OLAP Queries answering the 10 Business Questions (Blueprint Section 8)

-- Q1: What is GMV by month?
SELECT
    year_month,
    order_count,
    gmv,
    order_payment_value,
    aov
FROM gold.mart_executive_monthly
ORDER BY year_month;

-- Q2: How many orders are placed, delivered, and cancelled?
SELECT
    order_status,
    COUNT(*) AS order_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM gold.fct_orders
GROUP BY order_status
ORDER BY order_count DESC;

-- Q3: What is average order value?
SELECT
    COUNT(*) AS order_count,
    SUM(order_items_gmv) AS total_gmv,
    ROUND(AVG(order_items_gmv), 2) AS aov
FROM gold.fct_orders;

-- Q4: Which categories contribute most to sales?
SELECT
    product_category_name_english,
    items_sold,
    item_gmv
FROM gold.mart_category_performance
ORDER BY item_gmv DESC
LIMIT 10;

-- Q5: Which states or regions generate the most orders?
SELECT
    customer_state,
    order_count,
    unique_customer_count,
    gmv
FROM gold.mart_geography_performance
ORDER BY order_count DESC;

-- Q6: What is the payment-type distribution?
SELECT
    payment_type,
    payment_record_count,
    total_payment_value,
    ROUND(100.0 * total_payment_value / SUM(total_payment_value) OVER (), 2) AS value_share_pct
FROM gold.mart_payment_distribution
ORDER BY total_payment_value DESC;

-- Q7: How long does delivery take compared with the estimate?
SELECT
    ROUND(AVG(delivery_days), 2) AS avg_delivery_days,
    ROUND(AVG(estimated_delivery_days), 2) AS avg_estimated_days,
    ROUND(AVG(delivery_delay_days), 2) AS avg_delay_days,
    ROUND(100.0 * AVG(CASE WHEN is_late_delivery THEN 1.0 ELSE 0.0 END), 2) AS late_delivery_rate_pct
FROM gold.fct_orders
WHERE delivery_days IS NOT NULL;

-- Q8: What is the review-score distribution?
SELECT
    review_score,
    review_count,
    ROUND(100.0 * review_count / SUM(review_count) OVER (), 2) AS share_pct
FROM gold.mart_review_distribution
ORDER BY review_score DESC;

-- Q9: Which sellers have the highest order-item volume?
SELECT
    seller_id,
    seller_city,
    seller_state,
    items_sold,
    item_gmv
FROM gold.mart_seller_performance
ORDER BY items_sold DESC, item_gmv DESC
LIMIT 10;

-- Q10: How do cancellations and delivery delays change over time?
SELECT
    year_month,
    order_count,
    cancelled_order_count,
    ROUND(100.0 * cancelled_order_count / NULLIF(order_count, 0), 2) AS cancellation_rate_pct,
    ROUND(100.0 * late_delivery_rate, 2) AS late_delivery_rate_pct
FROM gold.mart_executive_monthly
ORDER BY year_month;
