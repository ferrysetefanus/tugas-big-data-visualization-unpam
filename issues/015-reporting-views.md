# ISSUE-015 — Reporting views

| Field | Value |
|---|---|
| Phase | 5 |
| Status | TODO |
| Depends on | 014 |
| Blocks | 016 |

## Context

Superset sebaiknya membaca view yang ramping, bukan join tabel mentah. Empat view
menjadi kontrak antara DWH dan dashboard.

## Scope

**In:** 4 view di schema `reporting` + index bila perlu.
**Out:** dataset/chart Superset.

## Files

- `sql/views/01_vw_ship_line.sql` (baru)
- `sql/views/02_vw_ship_mode_stats.sql` (baru)
- `sql/views/03_vw_sales_line.sql` (baru)
- `sql/views/04_vw_return_rate.sql` (baru)
- `scripts/apply-views.ps1` (baru)

## Implementation Notes

### `reporting.vw_ship_line`
Grain order line. Kolom: `order_line_id, order_id, order_date, order_date_key,
ship_date, ship_mode, sla_days, lead_time_days, is_on_time, region, state, city,
customer_key, product_key, sales, profit`.

### `reporting.vw_ship_mode_stats`
Grain ship mode: `ship_mode, sla_days, total_orders, avg_lead_time, p90_lead_time,
on_time_orders, on_time_rate`.
`p90_lead_time` = `percentile_cont(0.9) WITHIN GROUP (ORDER BY lead_time_days)`.

### `reporting.vw_sales_line`
Grain order line: `order_id, order_date, order_date_key, category, sub_category,
segment, region, ship_mode, sales, profit, discount, quantity, margin_pct`.

### `reporting.vw_return_rate`
Grain category: `category, total_orders, returned_orders, return_rate`.
Return dihitung pada level order; satu order dapat menyumbang ke beberapa kategori.

Aturan:
- Kolom eksplisit, **tanpa `SELECT *`**.
- Sertakan kolom filter: tanggal, region, state, ship_mode, category, segment.
- `CREATE OR REPLACE VIEW`.
- Cast aman (`NULLIF` untuk pembagi).

## Acceptance Criteria

- [ ] `vw_ship_line` = 9.994 baris.
- [ ] `vw_sales_line` = 9.994 baris.
- [ ] `vw_ship_mode_stats` = 4 baris.
- [ ] `vw_return_rate` = 3 baris (Furniture, Office Supplies, Technology).
- [ ] `on_time_rate` keseluruhan = 0,672604 (± 0,0001).
- [ ] `p90_lead_time` keseluruhan = 6.
- [ ] `scripts/apply-views.ps1` dapat dijalankan dua kali.
- [ ] Tidak ada `SELECT *` di file view.

## Verification

```powershell
.\scripts\apply-views.ps1
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT count(*) FROM reporting.vw_ship_line;
   SELECT count(*) FROM reporting.vw_ship_mode_stats;
   SELECT count(*) FROM reporting.vw_return_rate;
   SELECT avg(on_time_rate) FROM reporting.vw_ship_mode_stats;
   SELECT max(p90_lead_time) FROM reporting.vw_ship_mode_stats;"
Select-String -Path sql/views/*.sql -Pattern "select \*"
```

## Agent Prompt

> Kerjakan ISSUE-015. Buat empat reporting view sesuai `docs/data-dictionary.md`,
> plus `scripts/apply-views.ps1`. Gunakan kolom eksplisit, `CREATE OR REPLACE VIEW`,
> dan pembagian yang aman. Verifikasi count, on-time rate, P90, dan pastikan tidak ada
> `SELECT *`.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(reporting): add dashboard views`.
