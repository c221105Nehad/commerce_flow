
-- CommerceFlow
-- Database initialization
-- Execute while connected to the postgres database.

SELECT 'CREATE DATABASE commerceflow_db'
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_database
    WHERE datname = 'commerceflow_db'
)
\gexec
