select
    md5(r.review_id || '-' || r.order_id) as review_key,
    r.review_id,
    r.order_id,
    md5(o.customer_id) as customer_key,
    cast(strftime(o.order_purchase_timestamp::date, '%Y%m%d') as integer) as order_date_key,
    o.order_status,
    r.review_score,
    r.review_comment_title is not null as has_comment_title,
    r.review_comment_message is not null as has_comment_message,
    r.review_creation_date,
    r.review_answer_timestamp
from {{ ref('stg_order_reviews') }} as r
inner join {{ ref('stg_orders') }} as o
    on r.order_id = o.order_id
