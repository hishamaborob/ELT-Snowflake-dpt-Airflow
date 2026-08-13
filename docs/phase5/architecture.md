# Phase 5 Architecture

```mermaid
flowchart LR
    Raw["raw.RAW_CUSTOMERS\nraw.RAW_ORDERS"] --> Validator["validate_pipeline.py"]
    Staging["staging.stg_customers\nstaging.stg_orders"] --> Validator
    Fact["analytics.fct_sales_performance"] --> Validator

    Validator --> Counts["Volume + key checks"]
    Validator --> Coverage["Completed-order date coverage"]
    Validator --> Drift["Order totals + metric reconciliation"]
    Counts --> Result["PASS or non-zero failure"]
    Coverage --> Result
    Drift --> Result
```
