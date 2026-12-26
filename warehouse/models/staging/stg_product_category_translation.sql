select
    lower(trim(product_category_name)) as product_category_name,
    lower(trim(product_category_name_english)) as product_category_name_english,
    ingested_at,
    source_file,
    batch_id
from {{ source('bronze', 'product_category_translation') }}
where product_category_name is not null
