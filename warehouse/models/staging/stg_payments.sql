select
    trim(order_id) as order_id,
    try_cast(payment_sequential as integer) as payment_sequential,
    lower(trim(payment_type)) as payment_type,
    try_cast(payment_installments as integer) as payment_installments,
    try_cast(payment_value as decimal(12, 2)) as payment_value,
    ingested_at,
    source_file,
    batch_id
from {{ source('bronze', 'payments') }}
where order_id is not null
  and payment_sequential is not null
