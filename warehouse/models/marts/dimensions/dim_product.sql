select
    md5(product_id) as product_key,
    product_id,
    product_category_name_pt,
    product_category_name_english,
    has_english_translation,
    product_name_length,
    product_description_length,
    product_photos_qty,
    product_weight_g,
    product_length_cm,
    product_height_cm,
    product_width_cm
from {{ ref('int_products_enriched') }}
