select
    s.seller_id,
    s.seller_city,
    s.seller_state,
    count(*) as items_sold,
    count(distinct f.order_id) as order_count,
    sum(f.item_price)::decimal(14, 2) as item_gmv
from {{ ref('fct_order_items') }} as f
inner join {{ ref('dim_seller') }} as s
    on f.seller_key = s.seller_key
group by
    s.seller_id,
    s.seller_city,
    s.seller_state
order by items_sold desc, item_gmv desc
