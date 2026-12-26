select
    md5(oi.order_id || '-' || cast(oi.order_item_id as varchar)) as order_item_key,
    oi.order_id,
    oi.order_item_id,
    md5(o.customer_id) as customer_key,
    md5(oi.product_id) as product_key,
    md5(oi.seller_id) as seller_key,
    cast(strftime(o.order_purchase_timestamp::date, '%Y%m%d') as integer) as order_date_key,
    o.order_status,
    o.order_purchase_timestamp,
    oi.shipping_limit_date,
    oi.price as item_price,
    oi.freight_value,
    (oi.price + oi.freight_value)::decimal(12, 2) as item_gross_value
from {{ ref('stg_order_items') }} as oi
inner join {{ ref('stg_orders') }} as o
    on oi.order_id = o.order_id
