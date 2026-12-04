# ISSUE-004 — Profiling & data dictionary

| Field | Value |
|---|---|
| Phase | 1 |
| Status | TODO |
| Depends on | 003 |
| Blocks | 005 |

## Context

Angka acuan sudah diketahui (9.994 baris, 5.009 order, 793 customer, 1.862 produk,
296 return, 632 geo). Issue ini memformaliskannya menjadi laporan profiling yang
dapat direproduksi dan menjadi dasar DDL.

## Scope

**In:** script profiling, laporan markdown, validasi angka.
**Out:** DDL, pipeline, perubahan data sumber.

## Files

- `scripts/profile_source.py` (baru)
- `docs/profiling-report.md` (baru)
- `docs/data-dictionary.md` (update bila ada temuan)

## Steps

1. Tulis script Python (pandas) yang membaca 3 sheet.
2. Hitung: row count, distinct, null, duplikat, rentang tanggal, distribusi
   kategori/ship mode/segment/region, konflik postal, produk dengan >1 nama,
   lead time min/max/mean.
3. Tulis ringkasan JSON ke stdout dan laporan markdown.
4. Bandingkan dengan angka acuan; jika beda, hentikan dan laporkan.

## Acceptance Criteria

- [ ] Script berjalan tanpa error dengan `python scripts/profile_source.py`.
- [ ] Laporan memuat angka: 9.994 / 5.009 / 793 / 1.862 / 296 / 4 / 632.
- [ ] Laporan mencatat 32 Product ID dengan >1 nama dan 11 pasangan city-state
      dengan postal ganda.
- [ ] Laporan mencatat `order_date` 2014-01-03..2017-12-30 dan `ship_date` maks 2018-01-05.
- [ ] Tidak ada file di `data/` yang berubah.

## Verification

```powershell
python scripts/profile_source.py
python scripts/profile_source.py | Select-String "orders_rows"
Get-Content docs/profiling-report.md -TotalCount 40
(Get-Item data/sample_-_superstore.xlsx).Length
```

## Agent Prompt

> Kerjakan ISSUE-004. Buat `scripts/profile_source.py` (pandas) yang memprofil 3 sheet
> dan menghasilkan `docs/profiling-report.md`. Fokus pada angka acuan, kualitas data
> (produk nama ganda, postal ganda, return tanpa tanggal), dan distribusi. Jangan
> mengubah Excel. Jika ada angka yang berbeda dari kontrak data, laporkan sebagai
> blocker, jangan menyesuaikan laporan agar cocok.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `docs(data): add reproducible profiling report`.
