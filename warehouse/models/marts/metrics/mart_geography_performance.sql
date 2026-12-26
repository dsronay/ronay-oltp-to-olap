with unique_customer_orders as (
    select
        c.customer_unique_id,
        c.customer_state,
        count(distinct f.order_id) as orders_per_unique_customer
    from {{ ref('fct_orders') }} as f
    inner join {{ ref('dim_customer') }} as c
        on f.customer_key = c.customer_key
    group by c.customer_unique_id, c.customer_state
),
repeat_by_state as (
    select
        customer_state,
        count(*) as unique_customer_count,
        count(*) filter (where orders_per_unique_customer > 1) as repeat_customer_count
    from unique_customer_orders
    group by customer_state
)
select
    c.customer_state,
    count(*) as order_count,
    r.unique_customer_count,
    r.repeat_customer_count,
    sum(f.order_items_gmv)::decimal(14, 2) as gmv,
    avg(f.delivery_days)::double as average_delivery_days,
    avg(case when f.is_late_delivery is not null then case when f.is_late_delivery then 1.0 else 0.0 end end) as late_delivery_rate
from {{ ref('fct_orders') }} as f
inner join {{ ref('dim_customer') }} as c
    on f.customer_key = c.customer_key
inner join repeat_by_state as r
    on c.customer_state = r.customer_state
group by
    c.customer_state,
    r.unique_customer_count,
    r.repeat_customer_count
order by order_count desc, gmv desc
