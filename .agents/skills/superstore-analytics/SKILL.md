---
name: superstore-analytics
description: Prosedur membangun dan memelihara pipeline Apache Hop, DWH PostgreSQL, dan dashboard Superset untuk proyek Superstore. Gunakan saat mengeksekusi issue di repo ini.
---

# Superstore Analytics — Project Skill

Skill ini berisi prosedur spesifik proyek. Untuk **apa pun** yang menyentuh `.hpl`/`.hwf`,
muat juga skill `apache-hop-development` dan patuhi `STANDARDS.md`-nya.

## Kapan dipakai

- Mengeksekusi issue di `issues/`
- Membuat/mengubah pipeline Hop, DDL, view, atau script verifikasi
- Provisioning Superset
- Debugging ETL atau dashboard

## Prasyarat

1. `docker/.env` sudah dibuat dari `.env.example`.
2. `docker compose -f docker/docker-compose.yml up -d --build` sehat.
3. `issues/README.md` menunjukkan dependency issue sudah `DONE`.

## Peta data singkat

```
Excel ──► stg.orders_raw / returns_raw / people_raw   (semua text)
              │
              ▼
     dwh.dim_* + dwh.fact_sales / fact_returns
              │
              ▼
     reporting.vw_*  ──►  Superset dataset  ──►  chart  ──►  dashboard
```

Detail: `references/data-model.md`.

## Resep 1 — Menambah pipeline staging

1. Baca `references/hop-conventions.md` bagian "Staging pattern".
2. Buat `hop/pipelines/NN_load_stg_<entity>.hpl`.
3. Transform: `ExcelInput` → `Select Values` → `TableOutput` ke `stg.<entity>_raw`.
4. Tambahkan `_batch_id` dan `_loaded_at` lewat `Add constants` / `SystemInfo`.
5. Truncate target dilakukan di workflow orchestrator, bukan di pipeline ini.
6. Verifikasi: jalankan pipeline 2×, row count harus sama.

## Resep 2 — Menambah dimensi

1. DDL di `sql/ddl/` (identity PK, unique natural key).
2. Pipeline membaca `stg`, membersihkan, deduplikasi, lalu `TableOutput` ke `dwh.dim_*`.
3. Urutkan stream secara deterministik sebelum insert (agar surrogate key stabil).
4. Canonical product name: ambil nama pada `order_date` paling awal.
5. Verifikasi count + tidak ada duplikat natural key.

## Resep 3 — Menambah fact

1. Baca `stg`, lakukan `Stream Lookup` ke setiap dimensi untuk mengambil surrogate key.
2. Jangan `JOIN` besar di `Table Input` (melanggar STANDARDS).
3. Hitung measure turunan dengan `Calculator` (native).
4. `Select Values` terakhir → `TableOutput` ke `dwh.fact_*`.
5. Verifikasi: total sales/profit sama dengan staging, tidak ada key `NULL`.

## Resep 4 — Menambah view reporting

1. View di `sql/views/NN_<name>.sql`, schema `reporting`.
2. Kolom eksplisit, tanpa `SELECT *`.
3. Sertakan kolom filter Superset: tanggal, region, state, ship_mode, category, segment.
4. Verifikasi dengan `EXPLAIN` dan sample query.

## Resep 5 — Provisioning Superset

Ikuti `references/superset-provisioning.md`. Urutan wajib:
database → dataset → chart → dashboard → export ZIP.

## Verifikasi standar

```powershell
.\scripts\verify.ps1
```

Cek manual cepat:

```sql
SELECT count(*) FROM stg.orders_raw;        -- 9994
SELECT count(*) FROM dwh.fact_sales;        -- 9994
SELECT count(*) FROM dwh.dim_customer;      -- 793
SELECT count(*) FROM dwh.dim_product;       -- 1862
SELECT count(*) FROM dwh.dim_geo;           -- 632
SELECT count(*) FROM dwh.fact_returns;      -- 296
```

## Tabel keputusan

| Situasi | Tindakan |
|---|---|
| Row count beda | Cek sheet, header, tipe, baris kosong; jangan lanjut |
| Surrogate key `NULL` di fact | Ada natural key yang tidak match dimensi; perbaiki lookup |
| Superset tidak bisa connect | Cek psycopg2 di image + host `postgres` + role `dwh` |
| `hop-run` exit ≠ 0 | Baca log container; cek `${PROJECT_HOME}` dan nama koneksi |
| XML ditolak Hop | Bandingkan `<type>` dengan test case di skill Hop |
| Dashboard kosong | Cek dataset refresh + filter tanggal + grant schema |

## Larangan

- Jangan memakai `hop-gui` untuk menulis pipeline (hanya inspeksi).
- Jangan menambah schema/tabel di luar `stg`, `dwh`, `reporting` tanpa issue.
- Jangan mengubah SLA atau aturan kanonik tanpa keputusan manusia.
