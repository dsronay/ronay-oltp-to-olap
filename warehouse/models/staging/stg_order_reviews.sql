select
    trim(review_id) as review_id,
    trim(order_id) as order_id,
    try_cast(review_score as integer) as review_score,
    nullif(trim(review_comment_title), '') as review_comment_title,
    nullif(trim(review_comment_message), '') as review_comment_message,
    try_cast(nullif(trim(review_creation_date), '') as timestamp) as review_creation_date,
    try_cast(nullif(trim(review_answer_timestamp), '') as timestamp) as review_answer_timestamp,
    ingested_at,
    source_file,
    batch_id
from {{ source('bronze', 'order_reviews') }}
where review_id is not null
  and order_id is not null
