-- Skema dasar. Dijalankan sebagai user DWH pada database superstore_dwh.
-- Detail tabel dibuat pada ISSUE-005.

CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS dwh;
CREATE SCHEMA IF NOT EXISTS reporting;

COMMENT ON SCHEMA stg IS 'Staging: data mentah dari Excel, semua kolom text';
COMMENT ON SCHEMA dwh IS 'Dimensional model: dimensi dan fact';
COMMENT ON SCHEMA reporting IS 'View siap pakai untuk Superset';
