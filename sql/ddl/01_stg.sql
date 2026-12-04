-- ============================================================
-- ISSUE-005 - Staging DDL (schema stg)
-- DESTRUCTIVE: drops and recreates every staging table.
-- Use only for setup/rebuild. The ETL workflow never runs this.
-- Contract: docs/data-dictionary.md sections 1-4.
-- ============================================================

DROP TABLE IF EXISTS stg.orders_raw CASCADE;
DROP TABLE IF EXISTS stg.returns_raw CASCADE;
DROP TABLE IF EXISTS stg.people_raw CASCADE;

-- Orders sheet: 21 source columns, all stored as text.
CREATE TABLE stg.orders_raw (
    row_id        text,
    order_id      text,
    order_date    text,
    ship_date     text,
    ship_mode     text,
    customer_id   text,
    customer_name text,
    segment       text,
    country       text,
    city          text,
    state         text,
    postal_code   text,
    region        text,
    product_id    text,
    category      text,
    sub_category  text,
    product_name  text,
    sales         text,
    quantity      text,
    discount      text,
    profit        text,
    _batch_id     text NOT NULL,
    _loaded_at    timestamptz NOT NULL DEFAULT now()
);

COMMENT ON TABLE stg.orders_raw IS
    'Raw Orders sheet (all text); loaded by ISSUE-006 pipeline';

-- Returns sheet: order-level return flag.
CREATE TABLE stg.returns_raw (
    returned   text,
    order_id   text,
    _batch_id  text NOT NULL,
    _loaded_at timestamptz NOT NULL DEFAULT now()
);

COMMENT ON TABLE stg.returns_raw IS
    'Raw Returns sheet (all text); loaded by ISSUE-006 pipeline';

-- People sheet: one regional manager per region.
CREATE TABLE stg.people_raw (
    person     text,
    region     text,
    _batch_id  text NOT NULL,
    _loaded_at timestamptz NOT NULL DEFAULT now()
);

COMMENT ON TABLE stg.people_raw IS
    'Raw People sheet (all text); loaded by ISSUE-006 pipeline';
