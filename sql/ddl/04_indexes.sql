-- ============================================================
-- ISSUE-005 - Filter indexes for Superset queries
-- Safe to rerun: IF NOT EXISTS keeps the file idempotent.
-- Tables are recreated by 03_facts.sql, so indexes are rebuilt.
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_fact_sales_order_date_key
    ON dwh.fact_sales (order_date_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_ship_date_key
    ON dwh.fact_sales (ship_date_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_ship_mode_key
    ON dwh.fact_sales (ship_mode_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_geo_key
    ON dwh.fact_sales (geo_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_product_key
    ON dwh.fact_sales (product_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_customer_key
    ON dwh.fact_sales (customer_key);

CREATE INDEX IF NOT EXISTS idx_fact_returns_order_date_key
    ON dwh.fact_returns (order_date_key);
