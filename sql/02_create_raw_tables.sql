
-- =====================================================
-- COMMERCEFLOW
-- PHASE 2.3: RAW LAYER TABLE INITIALIZATION
-- PostgreSQL 18
-- =====================================================

-- -----------------------------------------------------
-- 1. INGESTION BATCH METADATA
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.ingestion_batches (

    batch_id UUID PRIMARY KEY,

    source_file TEXT NOT NULL,

    source_path TEXT,

    source_checksum_sha256 CHAR(64),

    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    completed_at TIMESTAMPTZ,

    status TEXT NOT NULL DEFAULT 'started',

    rows_read BIGINT NOT NULL DEFAULT 0,

    rows_loaded BIGINT NOT NULL DEFAULT 0,

    error_message TEXT,

    CONSTRAINT chk_batch_status
        CHECK (status IN ('started', 'completed', 'failed')),

    CONSTRAINT chk_rows_read
        CHECK (rows_read >= 0),

    CONSTRAINT chk_rows_loaded
        CHECK (rows_loaded >= 0)
);


-- -----------------------------------------------------
-- 2. CUSTOMERS
-- Source: olist_customers_dataset.csv
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.customers (

    customer_id TEXT,
    customer_unique_id TEXT,
    customer_zip_code_prefix TEXT,
    customer_city TEXT,
    customer_state TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -----------------------------------------------------
-- 3. GEOLOCATION
-- Source: olist_geolocation_dataset.csv
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.geolocation (

    geolocation_zip_code_prefix TEXT,
    geolocation_lat TEXT,
    geolocation_lng TEXT,
    geolocation_city TEXT,
    geolocation_state TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -----------------------------------------------------
-- 4. ORDER ITEMS
-- Source: olist_order_items_dataset.csv
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.order_items (

    order_id TEXT,
    order_item_id TEXT,
    product_id TEXT,
    seller_id TEXT,
    shipping_limit_date TEXT,
    price TEXT,
    freight_value TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -----------------------------------------------------
-- 5. PAYMENTS
-- Source: olist_order_payments_dataset.csv
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.payments (

    order_id TEXT,
    payment_sequential TEXT,
    payment_type TEXT,
    payment_installments TEXT,
    payment_value TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -----------------------------------------------------
-- 6. REVIEWS
-- Source: olist_order_reviews_dataset.csv
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.reviews (

    review_id TEXT,
    order_id TEXT,
    review_score TEXT,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TEXT,
    review_answer_timestamp TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -----------------------------------------------------
-- 7. ORDERS
-- Source: olist_orders_dataset.csv
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.orders (

    order_id TEXT,
    customer_id TEXT,
    order_status TEXT,
    order_purchase_timestamp TEXT,
    order_approved_at TEXT,
    order_delivered_carrier_date TEXT,
    order_delivered_customer_date TEXT,
    order_estimated_delivery_date TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -----------------------------------------------------
-- 8. PRODUCTS
-- Source: olist_products_dataset.csv
-- Original column spellings are preserved.
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.products (

    product_id TEXT,
    product_category_name TEXT,
    product_name_lenght TEXT,
    product_description_lenght TEXT,
    product_photos_qty TEXT,
    product_weight_g TEXT,
    product_length_cm TEXT,
    product_height_cm TEXT,
    product_width_cm TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -----------------------------------------------------
-- 9. SELLERS
-- Source: olist_sellers_dataset.csv
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.sellers (

    seller_id TEXT,
    seller_zip_code_prefix TEXT,
    seller_city TEXT,
    seller_state TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -----------------------------------------------------
-- 10. CATEGORY TRANSLATION
-- Source: product_category_name_translation.csv
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS raw.category_translation (

    product_category_name TEXT,
    product_category_name_english TEXT,

    _batch_id UUID NOT NULL REFERENCES raw.ingestion_batches(batch_id),
    _source_file TEXT NOT NULL,
    _source_row_number BIGINT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- =====================================================
-- TABLE DOCUMENTATION
-- =====================================================

COMMENT ON TABLE raw.ingestion_batches IS
'Tracks ingestion batches, source files, status and row counts.';

COMMENT ON TABLE raw.customers IS
'Raw customer source records from Olist.';

COMMENT ON TABLE raw.geolocation IS
'Raw geolocation observations from Olist.';

COMMENT ON TABLE raw.orders IS
'Raw order transaction records from Olist.';

COMMENT ON TABLE raw.order_items IS
'Raw order item records from Olist.';

COMMENT ON TABLE raw.payments IS
'Raw payment records from Olist.';

COMMENT ON TABLE raw.reviews IS
'Raw customer review records from Olist.';

COMMENT ON TABLE raw.products IS
'Raw product catalog records from Olist.';

COMMENT ON TABLE raw.sellers IS
'Raw seller records from Olist.';

COMMENT ON TABLE raw.category_translation IS
'Raw Portuguese-to-English product category translations.';
