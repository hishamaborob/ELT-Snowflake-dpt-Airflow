{{ config(materialized='table', schema='analytics') }}

with completed_order_lines as (
    select
        orders.order_id,
        orders.customer_id,
        cast(orders.order_timestamp as date) as order_date,
        orders.currency,
        orders.line_total
    from {{ ref('stg_orders') }} as orders
    inner join {{ ref('stg_customers') }} as customers
        on orders.customer_id = customers.customer_id
    where orders.order_status = 'completed'
),

orders_at_order_grain as (
    select
        order_id,
        order_date,
        currency,
        sum(line_total) as order_revenue
    from completed_order_lines
    group by order_id, order_date, currency
)

select
    order_date,
    currency,
    sum(order_revenue) as total_revenue,
    count(*) as total_orders,
    avg(order_revenue) as average_order_value
from orders_at_order_grain
group by order_date, currency
