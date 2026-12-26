with item_agg as (
    select
        order_id,
        count(*) as item_count,
        sum(price)::decimal(12, 2) as order_items_gmv,
        sum(freight_value)::decimal(12, 2) as order_freight_value
    from {{ ref('stg_order_items') }}
    group by order_id
),
payment_agg as (
    select
        order_id,
        sum(payment_value)::decimal(12, 2) as order_payment_value
    from {{ ref('stg_payments') }}
    group by order_id
),
review_agg as (
    select
        order_id,
        avg(review_score)::double as review_score_avg
    from {{ ref('stg_order_reviews') }}
    group by order_id
)
select
    md5(o.order_id) as order_key,
    o.order_id,
    md5(o.customer_id) as customer_key,
    cast(strftime(o.order_purchase_timestamp::date, '%Y%m%d') as integer) as order_date_key,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    o.delivery_days,
    o.estimated_delivery_days,
    o.delivery_delay_days,
    o.is_late_delivery,
    coalesce(i.item_count, 0) as item_count,
    coalesce(i.order_items_gmv, 0)::decimal(12, 2) as order_items_gmv,
    coalesce(i.order_freight_value, 0)::decimal(12, 2) as order_freight_value,
    coalesce(p.order_payment_value, 0)::decimal(12, 2) as order_payment_value,
    r.review_score_avg
from {{ ref('int_orders_enriched') }} as o
left join item_agg as i
    on o.order_id = i.order_id
left join payment_agg as p
    on o.order_id = p.order_id
left join review_agg as r
    on o.order_id = r.order_id
