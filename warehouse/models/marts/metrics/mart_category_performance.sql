select
    p.product_category_name_english,
    p.product_category_name_pt,
    p.has_english_translation,
    count(*) as items_sold,
    count(distinct f.order_id) as order_count,
    sum(f.item_price)::decimal(14, 2) as item_gmv,
    sum(f.freight_value)::decimal(14, 2) as total_freight_value
from {{ ref('fct_order_items') }} as f
inner join {{ ref('dim_product') }} as p
    on f.product_key = p.product_key
group by
    p.product_category_name_english,
    p.product_category_name_pt,
    p.has_english_translation
order by item_gmv desc
