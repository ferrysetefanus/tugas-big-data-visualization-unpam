# ISSUE-006 — Pipeline Excel → `stg`

| Field | Value |
|---|---|
| Phase | 2 |
| Status | TODO |
| Depends on | 005 |
| Blocks | 007 |

## Context

Tiga sheet harus dimuat apa adanya ke staging. Pipeline harus kecil, native, dan
idempoten bila didahului truncate.

## Scope

**In:** 3 pipeline staging, parameter `BATCH_ID`, mapping kolom.
**Out:** truncate (workflow 007), dimensi/fact, validasi.

## Files

- `hop/pipelines/01_load_stg_orders.hpl` (baru)
- `hop/pipelines/02_load_stg_returns.hpl` (baru)
- `hop/pipelines/03_load_stg_people.hpl` (baru)

## Implementation Notes

- Sumber: `${DATA_HOME}/sample_-_superstore.xlsx`, sheet `Orders` / `Returns` / `People`.
- Pola: `ExcelInput` → `Select Values` → `TableOutput`.
- Semua kolom target `text`. Tanggal: baca sebagai Date, konversi ke String
  `yyyy-MM-dd`. Angka: konversi ke String dengan format tanpa pemisah ribuan.
- `Select Values` wajib melakukan rename ke `snake_case` dan memilih kolom target.
- `_batch_id` diisi dari parameter pipeline `BATCH_ID` (default `manual`).
  Konsultasikan `hop-parameters-documentation` di skill Hop untuk format XML parameter.
- `TableOutput`: koneksi `postgres`, schema `stg`, tabel target, `truncate=false`,
  `commit=1000`.
- Maksimum 6 transform per pipeline. Wajib notepad, layout 32px, nama ≤ 20 karakter.

## Acceptance Criteria

- [ ] Ketiga pipeline exit 0 saat dijalankan.
- [ ] `stg.orders_raw` = 9.994 baris, 21 kolom + `_batch_id` + `_loaded_at`.
- [ ] `stg.returns_raw` = 296 baris, 2 kolom + metadata.
- [ ] `stg.people_raw` = 4 baris, 2 kolom + metadata.
- [ ] `order_date` dan `ship_date` berformat `YYYY-MM-DD`.
- [ ] `sales`, `discount`, `profit` dapat di-cast ke numeric tanpa error.
- [ ] Tidak ada path absolut di XML.

## Verification

```powershell
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "TRUNCATE stg.orders_raw, stg.returns_raw, stg.people_raw;"
.\scripts\hop-run.ps1 -File pipelines/01_load_stg_orders.hpl
.\scripts\hop-run.ps1 -File pipelines/02_load_stg_returns.hpl
.\scripts\hop-run.ps1 -File pipelines/03_load_stg_people.hpl
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT 'orders' t, count(*) FROM stg.orders_raw
   UNION ALL SELECT 'returns', count(*) FROM stg.returns_raw
   UNION ALL SELECT 'people', count(*) FROM stg.people_raw;"
```

## Agent Prompt

> Kerjakan ISSUE-006. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Buat 3 pipeline staging dari Excel ke `stg.*_raw` sesuai `docs/data-dictionary.md`.
> Semua kolom staging text, tanggal `yyyy-MM-dd`, angka tanpa pemisah ribuan.
> Gunakan parameter `BATCH_ID`, koneksi `postgres`, dan patuhi STANDARDS (notepad,
> layout, limit transform). Verifikasi count dan format tanggal.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(etl): load superstore sheets into staging`.
