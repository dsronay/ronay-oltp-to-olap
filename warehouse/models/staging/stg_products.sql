select
    trim(product_id) as product_id,
    nullif(lower(trim(product_category_name)), '') as product_category_name,
    try_cast(nullif(trim(product_name_lenght), '') as integer) as product_name_length,
    try_cast(nullif(trim(product_description_lenght), '') as integer) as product_description_length,
    try_cast(nullif(trim(product_photos_qty), '') as integer) as product_photos_qty,
    try_cast(nullif(trim(product_weight_g), '') as double) as product_weight_g,
    try_cast(nullif(trim(product_length_cm), '') as double) as product_length_cm,
    try_cast(nullif(trim(product_height_cm), '') as double) as product_height_cm,
    try_cast(nullif(trim(product_width_cm), '') as double) as product_width_cm,
    ingested_at,
    source_file,
    batch_id
from {{ source('bronze', 'products') }}
where product_id is not null
