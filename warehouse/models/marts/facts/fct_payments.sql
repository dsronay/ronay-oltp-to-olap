select
    md5(p.order_id || '-' || cast(p.payment_sequential as varchar)) as payment_key,
    p.order_id,
    p.payment_sequential,
    md5(o.customer_id) as customer_key,
    cast(strftime(o.order_purchase_timestamp::date, '%Y%m%d') as integer) as order_date_key,
    o.order_status,
    p.payment_type,
    p.payment_installments,
    p.payment_value
from {{ ref('stg_payments') }} as p
inner join {{ ref('stg_orders') }} as o
    on p.order_id = o.order_id
