-- Reconcile fct_orders row count, item GMV, and payment value against Silver tables.
with gold_totals as (
    select
        count(*) as order_count,
        coalesce(sum(order_items_gmv), 0)::decimal(14, 2) as total_items_gmv,
        coalesce(sum(order_payment_value), 0)::decimal(14, 2) as total_payment_value
    from {{ ref('fct_orders') }}
),
silver_orders as (
    select count(*) as order_count from {{ ref('stg_orders') }}
),
silver_items as (
    select coalesce(sum(price), 0)::decimal(14, 2) as total_items_gmv from {{ ref('stg_order_items') }}
),
silver_payments as (
    select coalesce(sum(payment_value), 0)::decimal(14, 2) as total_payment_value from {{ ref('stg_payments') }}
)
select
    g.order_count as gold_order_count,
    so.order_count as silver_order_count,
    g.total_items_gmv as gold_items_gmv,
    si.total_items_gmv as silver_items_gmv,
    g.total_payment_value as gold_payment_value,
    sp.total_payment_value as silver_payment_value
from gold_totals as g
cross join silver_orders as so
cross join silver_items as si
cross join silver_payments as sp
where g.order_count <> so.order_count
   or g.total_items_gmv <> si.total_items_gmv
   or g.total_payment_value <> sp.total_payment_value
