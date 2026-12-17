
# CommerceFlow — Physical Data Model

## 1. Database

Database name: commerceflow_db

PostgreSQL schemas:

- raw
- staging
- marts

## 2. Raw Layer

Nine source tables:

- customers
- geolocation
- orders
- order_items
- payments
- reviews
- products
- sellers
- category_translation

Raw-layer design:

- Preserve source column names.
- Initially store source values as TEXT.
- No destructive transformations.
- Preserve duplicate source records.
- Add ingestion metadata:
  - _batch_id
  - _source_file
  - _source_row_number
  - _ingested_at

## 3. Staging Layer

dbt models:

- stg_customers
- stg_orders
- stg_order_items
- stg_payments
- stg_reviews
- stg_products
- stg_sellers
- stg_geolocation
- stg_category_translation

Responsibilities:

- Data type conversion.
- Column standardization.
- Null handling.
- Source validation.
- Data quality flags.
- Relationship validation.

## 4. Dimensional Model

### Dimensions

dim_customers
Grain: One customer record per customer_id.
Surrogate key: customer_key.

dim_products
Grain: One product per product_id.
Surrogate key: product_key.

dim_sellers
Grain: One seller per seller_id.
Surrogate key: seller_key.

dim_date
Grain: One calendar date.
Primary key: date_key (YYYYMMDD).

### Facts

fact_orders
Grain: One order.
Primary key: order_id.

fact_order_items
Grain: One item within an order.
Composite key: order_id + order_item_id.

fact_payments
Grain: One payment sequence within an order.
Composite key: order_id + payment_sequential.

fact_reviews
Grain: One review/order pair.
Surrogate key: review_key.
Candidate alternate key: review_id + order_id.

## 5. Data Type Standards

- Source IDs: VARCHAR(32)
- ZIP prefixes: VARCHAR(5)
- Monetary values: NUMERIC(12,2)
- Measurements: NUMERIC(10,2)
- Review scores: SMALLINT
- Original source event timestamps: TIMESTAMP
- Warehouse ingestion timestamps: TIMESTAMPTZ
- Surrogate keys: BIGINT GENERATED AS IDENTITY
- Descriptive text: TEXT

## 6. Integrity Strategy

- Enforce uniqueness of dimension business keys.
- Enforce uniqueness of fact-table grain.
- Enforce appropriate dimension foreign keys.
- Validate child fact order references through dbt.
- Preserve expected missing values.
- Flag source anomalies rather than silently modifying them.

## 7. Additional Design Decisions

- customer_unique_id identifies the actual buyer
  across different customer_id records.
- review_id is not independently unique.
- ZIP prefixes are not unique in geolocation.
- Missing English category translations are allowed.
- Child fact tables are not blindly joined before aggregation.
- Missing dates remain NULL rather than using
  fabricated calendar dates.
- Event timestamp chronology violations are
  preserved and flagged.
