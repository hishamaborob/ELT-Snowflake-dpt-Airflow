# Phase 2 Architecture

```mermaid
flowchart LR
    Generator["extract_load.py\nFaker + seeded random"] --> Customers["data/raw/customers.csv\n50 profiles"]
    Generator --> Orders["data/raw/orders.json\n100 orders + nested items"]

    Customers --> Loader["setup_duckdb.py\nread_csv_auto"]
    Orders --> Loader["setup_duckdb.py\nread_json_auto"]

    Loader --> Warehouse["warehouse/ecommerce.duckdb"]
    Warehouse --> RawCustomers["raw.RAW_CUSTOMERS"]
    Warehouse --> RawOrders["raw.RAW_ORDERS\nitems: nested list"]

    RawCustomers --> Next["Phase 3 dbt models"]
    RawOrders --> Next
```
