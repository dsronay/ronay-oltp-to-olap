select
    md5(c.customer_id) as customer_key,
    c.customer_id,
    c.customer_unique_id,
    c.customer_zip_code_prefix,
    c.customer_city,
    c.customer_state,
    g.geolocation_lat as customer_lat,
    g.geolocation_lng as customer_lng
from {{ ref('stg_customers') }} as c
left join {{ ref('stg_geolocation') }} as g
    on c.customer_zip_code_prefix = g.geolocation_zip_code_prefix
