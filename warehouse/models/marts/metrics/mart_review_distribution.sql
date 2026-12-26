select
    review_score,
    count(*) as review_count
from {{ ref('fct_reviews') }}
group by review_score
order by review_score desc
