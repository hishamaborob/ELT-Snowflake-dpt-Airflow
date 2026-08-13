{{ config(materialized='view', schema='staging') }}

with ranked_customers as (
    select
        cast(customer_id as varchar) as customer_id,
        trim(cast(first_name as varchar)) as first_name,
        trim(cast(last_name as varchar)) as last_name,
        lower(trim(cast(email as varchar))) as email,
        trim(cast(phone as varchar)) as phone,
        trim(cast(city as varchar)) as city,
        upper(trim(cast(country as varchar))) as country,
        cast(created_at as timestamp) as created_at,
        row_number() over (
            partition by customer_id
            order by cast(created_at as timestamp) desc
        ) as customer_rank
    from {{ source('raw', 'raw_customers') }}
)

select
    customer_id,
    first_name,
    last_name,
    email,
    phone,
    city,
    country,
    created_at
from ranked_customers
where customer_rank = 1
