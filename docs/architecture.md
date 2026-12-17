
# CommerceFlow — System Architecture

## 1. Project Overview

CommerceFlow is an end-to-end e-commerce data warehouse and
analytics pipeline built using Python, PostgreSQL, dbt,
Apache Airflow, Docker, and Metabase.

The platform ingests historical e-commerce data, validates
and transforms it, and produces analytical datasets for
business reporting.

## 2. Architecture Pattern

- Primary approach: ELT
- Data organization: Medallion Architecture
- Warehouse modeling: Star Schema
- Processing: Batch
- Orchestration: Apache Airflow

## 3. Technology Stack

| Technology | Responsibility |
|---|---|
| Python | Data ingestion |
| PostgreSQL | Data warehouse |
| SQL | Data transformation |
| dbt | Transformation management |
| Apache Airflow | Workflow orchestration |
| Docker | Containerization |
| Metabase | Business intelligence |
| Git/GitHub | Version control |

## 4. Data Architecture

### Bronze — Raw

- Stores source-shaped records.
- Retains original source values.
- Tracks ingestion batches and source lineage.
- Avoids destructive cleaning.

### Silver — Staging

- Standardizes column names.
- Converts data types.
- Handles missing values appropriately.
- Applies data-quality rules.
- Preserves suspicious source records with quality flags.

### Gold — Marts

- Contains fact and dimension tables.
- Implements dimensional modeling.
- Provides business-ready analytical datasets.

## 5. Initial Warehouse Model

### Fact Tables

- fact_orders
- fact_order_items
- fact_payments
- fact_reviews

### Dimension Tables

- dim_customers
- dim_products
- dim_sellers
- dim_date

### Additional Source Data

Geolocation records will initially remain in
the raw and staging layers pending a suitable
geographic modeling strategy.

## 6. Pipeline Execution

1. Airflow initiates a pipeline run.
2. Python reads and validates source batches.
3. Python loads data into PostgreSQL raw tables.
4. dbt builds staging models.
5. dbt executes data-quality tests.
6. dbt builds analytical marts.
7. Pipeline results and warnings are recorded.
8. Metabase consumes the analytical datasets.

## 7. Incremental Processing

Historical records will be replayed in date-based
batches to simulate incremental ingestion.

This is a controlled simulation and does not
represent a live transaction stream or CDC system.

## 8. Data Quality Strategy

Critical structural and referential integrity
violations will be treated as errors.

Expected missing values and known source anomalies
will be preserved and monitored through warnings.

## 9. Scope Limitations

Version 1 will focus on a moderate-scale batch
data engineering architecture.

Kafka, Spark, Kubernetes, and a separate cloud
data lake are intentionally excluded from the
initial implementation.
