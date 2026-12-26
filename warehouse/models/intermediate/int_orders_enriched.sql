select
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    case
        when o.order_delivered_customer_date is not null
         and o.order_purchase_timestamp is not null
            then datediff('day', o.order_purchase_timestamp, o.order_delivered_customer_date)
    end as delivery_days,
    case
        when o.order_estimated_delivery_date is not null
         and o.order_purchase_timestamp is not null
            then datediff('day', o.order_purchase_timestamp, o.order_estimated_delivery_date)
    end as estimated_delivery_days,
    case
        when o.order_delivered_customer_date is not null
         and o.order_estimated_delivery_date is not null
            then datediff('day', o.order_estimated_delivery_date, o.order_delivered_customer_date)
    end as delivery_delay_days,
    case
        when o.order_delivered_customer_date is not null
         and o.order_estimated_delivery_date is not null
            then o.order_delivered_customer_date > o.order_estimated_delivery_date
    end as is_late_delivery
from {{ ref('stg_orders') }} as o
