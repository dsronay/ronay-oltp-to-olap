with date_spine as (
    select
        unnest(generate_series(date '2016-01-01', date '2026-12-31', interval 1 day))::date as date_day
)
select
    cast(strftime(date_day, '%Y%m%d') as integer) as date_key,
    date_day,
    extract(year from date_day)::integer as year,
    extract(quarter from date_day)::integer as quarter,
    extract(month from date_day)::integer as month,
    strftime(date_day, '%Y-%m') as year_month,
    strftime(date_day, '%B') as month_name,
    extract(dayofweek from date_day)::integer as day_of_week,
    strftime(date_day, '%A') as day_name,
    extract(dayofweek from date_day) in (0, 6) as is_weekend
from date_spine
