# ISSUE-008 — `dim_date`

| Field | Value |
|---|---|
| Phase | 3 |
| Status | TODO |
| Depends on | 007 |
| Blocks | 011 |

## Context

`fact_sales` membutuhkan `order_date_key` dan `ship_date_key`. `ship_date` maksimum
adalah **2018-01-05**, jadi `dim_date` harus mencakup 2014-01-01 s/d 2018-01-31.

## Scope

**In:** pipeline `dim_date` 1.492 baris.
**Out:** dimensi lain, fact.

## Files

- `hop/pipelines/05_load_dim_date.hpl` (baru)

## Implementation Notes

- Rentang: 2014-01-01 .. 2018-01-31 inklusif = **1.492 baris**.
- `date_key` = `YYYYMMDD` integer.
- Kolom: `date_key, full_date, year, quarter, month, month_name, day,
  day_of_week, day_name, week_of_year, is_weekend`.
- Gunakan transform native (`RowGenerator` + kalkulasi tanggal + `Select Values`).
  Jangan memakai SQL `generate_series` di `Table Input` (melanggar STANDARDS).
- Urutkan berdasarkan tanggal sebelum output agar deterministik.
- Idempotent bila didahului truncate oleh workflow.

## Acceptance Criteria

- [ ] `dwh.dim_date` = 1.492 baris.
- [ ] `min(date_key)=20140101`, `max(date_key)=20180131`.
- [ ] Tidak ada gap: `max(full_date) - min(full_date) + 1 = count(*)`.
- [ ] `date_key = to_char(full_date,'YYYYMMDD')::int` untuk semua baris.
- [ ] `is_weekend` benar untuk Sabtu/Minggu.
- [ ] Rerun setelah truncate menghasilkan count sama.

## Verification

```powershell
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "TRUNCATE dwh.dim_date RESTART IDENTITY CASCADE;"
.\scripts\hop-run.ps1 -File pipelines/05_load_dim_date.hpl
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT count(*), min(date_key), max(date_key),
          max(full_date)-min(full_date)+1 AS span
   FROM dwh.dim_date;"
```

## Agent Prompt

> Kerjakan ISSUE-008. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Buat pipeline `05_load_dim_date.hpl` yang menghasilkan 1.492 baris tanggal
> 2014-01-01 s/d 2018-01-31 dengan seluruh kolom di `docs/data-dictionary.md`.
> Gunakan transform native dan layout STANDARDS. Verifikasi count, rentang, gap,
> dan is_weekend.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(etl): build dim_date`.
