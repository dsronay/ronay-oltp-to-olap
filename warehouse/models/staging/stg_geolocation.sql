-- Deterministic deduplication of geolocation by zip code prefix
-- so downstream geography joins never fan out.
select
    trim(geolocation_zip_code_prefix) as geolocation_zip_code_prefix,
    avg(try_cast(geolocation_lat as double)) as geolocation_lat,
    avg(try_cast(geolocation_lng as double)) as geolocation_lng,
    min(lower(trim(geolocation_city))) as geolocation_city,
    min(upper(trim(geolocation_state))) as geolocation_state,
    count(*) as raw_sample_count
from {{ source('bronze', 'geolocation') }}
where geolocation_zip_code_prefix is not null
  and trim(geolocation_zip_code_prefix) <> ''
group by trim(geolocation_zip_code_prefix)
