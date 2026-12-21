
-- CommerceFlow
-- Initialize logical database schemas.

CREATE SCHEMA IF NOT EXISTS raw;

CREATE SCHEMA IF NOT EXISTS staging;

CREATE SCHEMA IF NOT EXISTS marts;


-- Document schema responsibilities.

COMMENT ON SCHEMA raw IS
'Bronze layer: source-shaped records and ingestion metadata.';

COMMENT ON SCHEMA staging IS
'Silver layer: standardized and validated data transformations.';

COMMENT ON SCHEMA marts IS
'Gold layer: analytical fact tables, dimensions and business models.';
