select
    trim(seller_id) as seller_id,
    trim(seller_zip_code_prefix) as seller_zip_code_prefix,
    lower(trim(seller_city)) as seller_city,
    upper(trim(seller_state)) as seller_state,
    ingested_at,
    source_file,
    batch_id
from {{ source('bronze', 'sellers') }}
where seller_id is not null
