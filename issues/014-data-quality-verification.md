# ISSUE-014 — Data quality & `verify.ps1`

| Field | Value |
|---|---|
| Phase | 5 |
| Status | TODO |
| Depends on | 013 |
| Blocks | 015 |

## Context

ETL sudah lengkap, tetapi belum ada gerbang otomatis yang membuktikan kualitas data.
`scripts/verify.ps1` masih berupa skeleton dan akan gagal bila tabel belum ada.

## Scope

**In:** SQL assertion, rewrite `verify.ps1`, negative test.
**Out:** view reporting, Superset.

## Files

- `sql/validation/01_assertions.sql` (baru)
- `scripts/verify.ps1` (rewrite)

## Implementation Notes

Assertion memakai blok `DO $$ BEGIN ... RAISE EXCEPTION ... END $$;` agar
`psql -v ON_ERROR_STOP=1` mengembalikan exit ≠ 0. Cakup minimal:

| Cek | Nilai |
|---|---|
| `stg.orders_raw` | 9.994 |
| `stg.returns_raw` | 296 |
| `stg.people_raw` | 4 |
| `dwh.fact_sales` | 9.994 |
| `dwh.fact_returns` | 296 |
| `dwh.dim_customer` | 793 |
| `dwh.dim_product` | 1.862 |
| `dwh.dim_geo` | 632 |
| `dwh.dim_ship_mode` | 4 |
| `dwh.dim_region_manager` | 4 |
| `dwh.dim_date` | 1.492 |
| total sales staging vs fact | sama (toleransi 0.001) |
| total profit staging vs fact | sama (toleransi 0.001) |
| FK NULL di fact | 0 |
| duplikat natural key | 0 |
| `lead_time_days` | 0–7 |
| `order_line_id` unik | ya |

`verify.ps1` harus:
1. Menerima `-SkipEtl`.
2. Menjalankan `main.hwf` bila tidak `-SkipEtl`.
3. Menjalankan `psql -f /dev/stdin` dengan isi assertion (atau mount file).
4. Cek health Superset (warning saja bila belum jalan).
5. Exit ≠ 0 bila assertion gagal.

## Acceptance Criteria

- [ ] `.\scripts\verify.ps1 -SkipEtl` exit 0 pada database bersih.
- [ ] `.\scripts\verify.ps1` (dengan ETL) exit 0.
- [ ] Negative test: assertion dengan count yang salah menghasilkan exit ≠ 0.
- [ ] Output mencetak ringkasan setiap cek (PASS/FAIL).
- [ ] Tidak ada query yang bergantung pada Superset untuk lulus.

## Verification

```powershell
.\scripts\verify.ps1
.\scripts\verify.ps1 -SkipEtl

# negative test
$bad = (Get-Content sql/validation/01_assertions.sql -Raw) -replace "9994", "1"
$bad | docker compose -f docker/docker-compose.yml exec -T postgres `
  psql -U dwh -d superstore_dwh -v ON_ERROR_STOP=1
if ($LASTEXITCODE -eq 0) { throw "negative test TIDAK gagal — assertion lemah" }
```

## Agent Prompt

> Kerjakan ISSUE-014. Buat `sql/validation/01_assertions.sql` berisi semua cek di
> issue, lalu rewrite `scripts/verify.ps1` agar menjalankan ETL (opsional), assertion,
> dan health Superset. Pastikan exit code benar dan negative test terbukti gagal.
> Gunakan angka kontrak data; jangan melonggarkan assertion agar lulus.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus, termasuk negative test.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `test(data): add SQL assertions and verification script`.
