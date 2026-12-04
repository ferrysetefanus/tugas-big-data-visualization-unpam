# ISSUE-012 — `fact_returns`

| Field | Value |
|---|---|
| Phase | 4 |
| Status | TODO |
| Depends on | 007 |
| Blocks | 013 |

## Context

`Returns` hanya berisi 296 Order ID tanpa tanggal. Grain fact adalah order, bukan
order line. Tanggal diambil dari `Orders` agar bisa dianalisis per periode.

## Scope

**In:** pipeline `fact_returns` (296 baris) + lookup `dim_date`.
**Out:** `fact_sales`, view return rate.

## Files

- `hop/pipelines/12_load_fact_returns.hpl` (baru)

## Implementation Notes

- Sumber `stg.returns_raw` join logis ke `stg.orders_raw` per `order_id`
  untuk mengambil `order_date`.
- Jika satu order punya beberapa baris di `Orders`, ambil satu `order_date`
  (minimal) — return tetap satu baris per order.
- Lookup `dim_date` → `order_date_key`.
- Kolom: `order_id, order_date_key, _batch_id, _loaded_at`.
- Semua 296 order harus ditemukan di `Orders`; jika tidak, log dan gagal.
- Maksimum 8 transform.

## Acceptance Criteria

- [ ] `dwh.fact_returns` = 296 baris.
- [ ] `order_id` unik dan semuanya ada di `dwh.fact_sales`.
- [ ] Tidak ada `NULL` pada `order_date_key`.
- [ ] `order_date_key` cocok dengan tanggal order di `fact_sales`.
- [ ] Rerun setelah truncate menghasilkan count sama.

## Verification

```powershell
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "TRUNCATE dwh.fact_returns RESTART IDENTITY CASCADE;"
.\scripts\hop-run.ps1 -File pipelines/12_load_fact_returns.hpl
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT count(*), count(DISTINCT order_id) FROM dwh.fact_returns;
   SELECT count(*) FROM dwh.fact_returns r
   LEFT JOIN dwh.fact_sales s ON s.order_id=r.order_id
   WHERE s.order_id IS NULL;
   SELECT count(*) FROM dwh.fact_returns WHERE order_date_key IS NULL;"
```

## Agent Prompt

> Kerjakan ISSUE-012. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Buat `12_load_fact_returns.hpl`: baca returns, ambil order_date dari staging orders
> (satu tanggal per order), lookup dim_date, lalu tulis ke `dwh.fact_returns`.
> Pastikan 296 baris, unik, dan semua order ada di fact_sales.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(etl): build fact_returns`.
