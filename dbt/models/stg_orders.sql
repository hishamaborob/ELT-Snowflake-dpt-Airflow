{{ config(materialized='view', schema='staging') }}

select
    cast(orders.order_id as varchar) as order_id,
    cast(orders.customer_id as varchar) as customer_id,
    cast(orders.order_timestamp as timestamp) as order_timestamp,
    cast(orders.status as varchar) as order_status,
    cast(orders.currency as varchar) as currency,
    cast(orders.order_total as decimal(18, 2)) as order_total,
    cast(item_detail.product_id as varchar) as product_id,
    cast(item_detail.product_name as varchar) as product_name,
    cast(item_detail.category as varchar) as product_category,
    cast(item_detail.quantity as integer) as quantity,
    cast(item_detail.unit_price as decimal(18, 2)) as unit_price,
    cast(item_detail.line_total as decimal(18, 2)) as line_total
from {{ source('raw', 'raw_orders') }} as orders
cross join unnest(orders.items) as item(item_detail)
