-- Reconcile fct_order_items row count and price sum against stg_order_items.
with gold_items as (
    select
        count(*) as item_rows,
        coalesce(sum(item_price), 0)::decimal(14, 2) as total_item_price
    from {{ ref('fct_order_items') }}
),
silver_items as (
    select
        count(*) as item_rows,
        coalesce(sum(price), 0)::decimal(14, 2) as total_item_price
    from {{ ref('stg_order_items') }}
)
select
    g.item_rows as gold_rows,
    s.item_rows as silver_rows,
    g.total_item_price as gold_price,
    s.total_item_price as silver_price
from gold_items as g
cross join silver_items as s
where g.item_rows <> s.item_rows
   or g.total_item_price <> s.total_item_price
