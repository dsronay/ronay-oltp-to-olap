select
    trim(order_id) as order_id,
    try_cast(order_item_id as integer) as order_item_id,
    trim(product_id) as product_id,
    trim(seller_id) as seller_id,
    try_cast(nullif(trim(shipping_limit_date), '') as timestamp) as shipping_limit_date,
    try_cast(price as decimal(12, 2)) as price,
    try_cast(freight_value as decimal(12, 2)) as freight_value,
    ingested_at,
    source_file,
    batch_id
from {{ source('bronze', 'order_items') }}
where order_id is not null
  and order_item_id is not null
