select
    trim(customer_id) as customer_id,
    trim(customer_unique_id) as customer_unique_id,
    trim(customer_zip_code_prefix) as customer_zip_code_prefix,
    lower(trim(customer_city)) as customer_city,
    upper(trim(customer_state)) as customer_state,
    ingested_at,
    source_file,
    batch_id
from {{ source('bronze', 'customers') }}
where customer_id is not null
