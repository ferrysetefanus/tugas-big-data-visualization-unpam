# ISSUE-011 — `fact_sales`

| Field | Value |
|---|---|
| Phase | 4 |
| Status | TODO |
| Depends on | 008, 009, 010 |
| Blocks | 013, 014 |

## Context

Fact utama pada grain order line. Semua dimensi sudah tersedia; issue ini
menggabungkan staging dengan surrogate key dan menghitung measure shipping.

## Scope

**In:** pipeline `fact_sales` (9.994 baris), lookup 5 dimensi, measure turunan.
**Out:** `fact_returns`, orchestrator, view.

## Files

- `hop/pipelines/11_load_fact_sales.hpl` (baru)

## Implementation Notes

- Sumber `stg.orders_raw`.
- Lookup (Stream Lookup, bukan SQL join):
  - `dim_customer` on `customer_id`
  - `dim_product` on `product_id`
  - `dim_geo` on `(city,state,postal_code)`
  - `dim_ship_mode` on `ship_mode`
  - `dim_date` on `order_date` dan `ship_date` (dua lookup)
- Cast: `sales`, `discount`, `profit` ke numeric; `quantity` ke integer.
- Hitung:
  - `unit_price = sales / quantity`
  - `lead_time_days = ship_date - order_date`
  - `is_on_time = lead_time_days <= sla_days`
- `Select Values` terakhir menyusun kolom target; buang kolom bantu.
- Jika ada key `NULL`, arahkan ke cabang log/error dan **jangan** insert baris itu;
  laporkan jumlahnya.
- Maksimum 20 transform. Jika lebih, pecah menjadi sub-pipeline.

## Acceptance Criteria

- [ ] `dwh.fact_sales` = 9.994 baris.
- [ ] Tidak ada `NULL` pada `customer_key, product_key, geo_key, ship_mode_key,
      order_date_key, ship_date_key`.
- [ ] `sum(sales)` dan `sum(profit)` sama dengan staging (toleransi 0.001).
- [ ] `sum(quantity)` = 37.873 (nilai aktual sumber; konfirmasi saat profiling).
- [ ] `lead_time_days` antara 0 dan 7.
- [ ] `is_on_time` konsisten dengan `lead_time_days <= sla_days`.
- [ ] `order_line_id` unik.
- [ ] Rerun setelah truncate menghasilkan count sama.

## Verification

```powershell
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "TRUNCATE dwh.fact_sales RESTART IDENTITY CASCADE;"
.\scripts\hop-run.ps1 -File pipelines/11_load_fact_sales.hpl
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT count(*) FROM dwh.fact_sales;
   SELECT sum(sales::numeric), sum(profit::numeric), sum(quantity::int) FROM stg.orders_raw;
   SELECT sum(sales), sum(profit), sum(quantity) FROM dwh.fact_sales;
   SELECT count(*) FROM dwh.fact_sales WHERE customer_key IS NULL OR product_key IS NULL;
   SELECT min(lead_time_days), max(lead_time_days) FROM dwh.fact_sales;"
```

## Agent Prompt

> Kerjakan ISSUE-011. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Buat `11_load_fact_sales.hpl` yang membaca staging, melakukan Stream Lookup ke lima
> dimensi (termasuk dua lookup dim_date), menghitung unit_price/lead_time_days/
> is_on_time, lalu menulis ke `dwh.fact_sales`. Jangan memakai SQL join besar.
> Verifikasi count, total sales/profit/quantity, tidak ada key NULL, dan rentang
> lead time.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(etl): build fact_sales`.
