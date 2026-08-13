# Phase 3 Architecture

```mermaid
flowchart LR
    RawCustomers["raw.RAW_CUSTOMERS"] --> StgCustomers["staging.stg_customers\ndedupe + cast"]
    RawOrders["raw.RAW_ORDERS\nnested items"] --> StgOrders["staging.stg_orders\nUNNEST items to order lines"]
    StgCustomers --> Fact["analytics.fct_sales_performance\ndaily completed sales"]
    StgOrders --> Fact
    Fact --> Metrics["total revenue\ntotal orders\naverage order value"]
```
