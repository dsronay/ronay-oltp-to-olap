select
    d.year_month,
    count(*) as order_count,
    count(*) filter (where f.order_status = 'delivered') as delivered_order_count,
    count(*) filter (where f.order_status = 'canceled') as cancelled_order_count,
    sum(f.order_items_gmv)::decimal(14, 2) as gmv,
    sum(f.order_payment_value)::decimal(14, 2) as order_payment_value,
    avg(f.order_items_gmv)::decimal(12, 2) as aov,
    avg(f.delivery_days)::double as average_delivery_days,
    avg(case when f.is_late_delivery is not null then case when f.is_late_delivery then 1.0 else 0.0 end end) as late_delivery_rate,
    avg(f.review_score_avg)::double as average_review_score
from {{ ref('fct_orders') }} as f
inner join {{ ref('dim_date') }} as d
    on f.order_date_key = d.date_key
group by d.year_month
order by d.year_month
