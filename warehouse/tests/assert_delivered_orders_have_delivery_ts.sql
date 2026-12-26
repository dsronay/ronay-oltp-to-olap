{{ config(severity='warn') }}

-- Known Olist public dataset anomaly: 8 orders have status='delivered' with NULL delivery timestamp.
-- Configured as WARN so the anomaly remains visible in dbt test output without silent record drops.
select
    order_id,
    order_status,
    order_delivered_customer_date
from {{ ref('stg_orders') }}
where order_status = 'delivered'
  and order_delivered_customer_date is null
