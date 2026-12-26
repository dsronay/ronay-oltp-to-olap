select
    payment_type,
    count(*) as payment_record_count,
    count(distinct order_id) as order_count,
    sum(payment_value)::decimal(14, 2) as total_payment_value
from {{ ref('fct_payments') }}
group by payment_type
order by total_payment_value desc
