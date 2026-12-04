-- ============================================================
-- ISSUE-005 - Fact DDL (schema dwh)
-- DESTRUCTIVE: drops and recreates every fact table.
-- Use only for setup/rebuild. The ETL workflow never runs this.
-- Contract: docs/data-dictionary.md section 6.
-- ============================================================

DROP TABLE IF EXISTS dwh.fact_returns CASCADE;
DROP TABLE IF EXISTS dwh.fact_sales CASCADE;

-- Grain: one row per order line (Orders sheet row).
CREATE TABLE dwh.fact_sales (
    order_line_id   bigint PRIMARY KEY,
    order_id        text NOT NULL,
    order_date_key  integer NOT NULL,
    ship_date_key   integer NOT NULL,
    customer_key    bigint NOT NULL,
    product_key     bigint NOT NULL,
    geo_key         bigint NOT NULL,
    ship_mode_key   bigint NOT NULL,
    quantity        integer NOT NULL CHECK (quantity > 0),
    sales           numeric(12,4) NOT NULL CHECK (sales >= 0),
    discount        numeric(5,4) NOT NULL CHECK (discount >= 0 AND discount <= 1),
    profit          numeric(12,4) NOT NULL,
    unit_price      numeric(12,4) NOT NULL CHECK (unit_price >= 0),
    lead_time_days  integer NOT NULL CHECK (lead_time_days >= 0),
    is_on_time      boolean NOT NULL,
    _batch_id       text NOT NULL,
    _loaded_at      timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fact_sales_order_date_key_fkey
        FOREIGN KEY (order_date_key) REFERENCES dwh.dim_date (date_key),
    CONSTRAINT fact_sales_ship_date_key_fkey
        FOREIGN KEY (ship_date_key) REFERENCES dwh.dim_date (date_key),
    CONSTRAINT fact_sales_customer_key_fkey
        FOREIGN KEY (customer_key) REFERENCES dwh.dim_customer (customer_key),
    CONSTRAINT fact_sales_product_key_fkey
        FOREIGN KEY (product_key) REFERENCES dwh.dim_product (product_key),
    CONSTRAINT fact_sales_geo_key_fkey
        FOREIGN KEY (geo_key) REFERENCES dwh.dim_geo (geo_key),
    CONSTRAINT fact_sales_ship_mode_key_fkey
        FOREIGN KEY (ship_mode_key) REFERENCES dwh.dim_ship_mode (ship_mode_key)
);

COMMENT ON TABLE dwh.fact_sales IS
    'Sales fact at order-line grain (9994 rows)';

-- Grain: one row per returned order.
CREATE TABLE dwh.fact_returns (
    order_id       text PRIMARY KEY,
    order_date_key integer NOT NULL,
    _batch_id      text NOT NULL,
    _loaded_at     timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fact_returns_order_date_key_fkey
        FOREIGN KEY (order_date_key) REFERENCES dwh.dim_date (date_key)
);

COMMENT ON TABLE dwh.fact_returns IS
    'Returns fact at order grain (296 rows)';
