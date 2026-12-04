# Development Plan — Superstore Analytics

## 1. Ringkasan

Membangun platform analitik end-to-end dari satu file Excel menjadi dashboard operasional:
**Excel → Apache Hop → PostgreSQL (star schema) → Apache Superset**.

Fokus bisnis: **shipping operations** (lead time, SLA, on-time rate, ship mode)
ditambah satu halaman **Sales & Profit Context**.

Dataset: `data/sample_-_superstore.xlsx`
- `Orders` 9.994 baris (order line, 2014–2017)
- `Returns` 296 order
- `People` 4 regional manager

## 2. Tujuan

1. Pipeline ETL yang idempotent, tervalidasi, dan dapat dijalankan ulang kapan saja.
2. Dimensional model yang bersih: 6 dimensi + 2 fact + 4 reporting view.
3. Dashboard Superset 21 chart dalam 2 halaman, provisioning otomatis via REST.
4. Repo yang dapat dieksekusi agent AI tanpa konteks tambahan.
5. Dokumentasi operasional yang cukup untuk handover.

## 3. Non-goals

- Data eksternal / API / streaming.
- SCD Type 2 dan historisasi.
- Machine learning / prediksi.
- Map/geo chart (butuh data geospasial tambahan).
- Deployment cloud atau multi-tenant.
- Synthetic data (kecuali backlog ISSUE-019).

## 4. Arsitektur ringkas

```
data/*.xlsx
    │  ExcelInput (Hop)
    ▼
stg.*_raw  (all text, audit)
    │  dimensi & fact pipelines
    ▼
dwh.dim_* + dwh.fact_*
    │  view
    ▼
reporting.vw_*
    │  REST bootstrap
    ▼
Superset dataset → chart → dashboard
```

Detail: `docs/architecture.md`.

## 5. Fase & gate

Setiap fase hanya boleh dimulai jika gate fase sebelumnya lulus.

### Phase 0 — Environment
Isi: repo, compose, image Superset, koneksi Hop, permission mount.
Gate: `docker compose ps` sehat; smoke test Hop exit 0; Superset `/health` OK.
Issue: 001, 002, 003.

### Phase 1 — Data contract & DDL
Isi: profiling, data dictionary, DDL `stg`/`dwh`.
Gate: DDL berhasil dibuat di database kosong; data dictionary cocok dengan profil.
Issue: 004, 005.

### Phase 2 — Staging
Isi: pipeline Excel → `stg` untuk 3 sheet + workflow audit.
Gate: `stg.orders_raw` = 9.994, `returns_raw` = 296, `people_raw` = 4; rerun tidak menggandakan.
Issue: 006, 007.

### Phase 3 — Dimensions
Isi: `dim_date`, `dim_customer`, `dim_product`, `dim_geo`, `dim_ship_mode`, `dim_region_manager`.
Gate: count sesuai (793 / 1.862 / 632 / 4); tidak ada duplikat natural key.
Issue: 008, 009, 010.

### Phase 4 — Facts
Isi: `fact_sales`, `fact_returns`, orchestrator `main.hwf`.
Gate: `fact_sales` = 9.994; total sales & profit sama dengan staging; tidak ada surrogate key NULL.
Issue: 011, 012, 013.

### Phase 5 — Validation & views
Isi: SQL assertion, `verify.ps1`, 4 reporting view.
Gate: semua assertion lulus; view mengembalikan data yang sama dengan fact.
Issue: 014, 015.

### Phase 6 — Superset
Isi: database, 4 dataset, 21 chart, 2 dashboard, export ZIP.
Gate: semua aset ada via API; dashboard render tanpa error.
Issue: 016, 017.

### Phase 7 — Handover
Isi: runbook final, README, status issue, ZIP backup.
Gate: orang lain bisa menjalankan dari nol mengikuti runbook.
Issue: 018.

## 6. Dependency graph

```
001 ─► 002 ─► 003 ─► 004 ─► 005 ─► 006 ─► 007 ─┬─► 008 ─┐
                                                ├─► 009 ─┼─► 011 ─┐
                                                └─► 010 ─┘        ├─► 013 ─► 014 ─► 015 ─► 016 ─► 017 ─► 018
                                                     012 ────────┘
019 (backlog, independen)
```

## 7. Issue & estimasi urutan

| ID | Judul | Phase | Depends |
|---|---|---|---|
| 001 | Repo bootstrap & git | 0 | — |
| 002 | Docker Compose core | 0 | 001 |
| 003 | Hop project runtime & permission gate | 0 | 002 |
| 004 | Profiling & data dictionary | 1 | 003 |
| 005 | DDL `stg` + `dwh` | 1 | 004 |
| 006 | Pipeline Excel → `stg` | 2 | 005 |
| 007 | Workflow staging & audit | 2 | 006 |
| 008 | `dim_date` | 3 | 007 |
| 009 | `dim_customer` + `dim_product` | 3 | 007 |
| 010 | `dim_geo` + `dim_ship_mode` + `dim_region_manager` | 3 | 007 |
| 011 | `fact_sales` | 4 | 009, 010 |
| 012 | `fact_returns` | 4 | 007 |
| 013 | Orchestrator `main.hwf` | 4 | 011, 012 |
| 014 | Data quality & `verify.ps1` | 5 | 013 |
| 015 | Reporting views | 5 | 014 |
| 016 | Superset datasource & dataset | 6 | 015 |
| 017 | Superset chart & dashboard | 6 | 016 |
| 018 | Docs & handover | 7 | 017 |
| 019 | Synthetic data generator | — | backlog |

Tidak ada estimasi jam. Urutan dan gate yang mengatur eksekusi.

## 8. Strategi pengujian

| Level | Alat | Cakupan |
|---|---|---|
| Runtime | `hop-run` exit code | pipeline dapat dieksekusi |
| Row count | SQL | 3 sheet + 6 dimensi + 2 fact |
| Reconciliation | SQL | total sales/profit staging vs fact |
| Integritas | SQL | FK orphan, duplikat natural key, key NULL |
| Idempotensi | jalankan 2× | count tidak berubah |
| Superset | REST + UI | 4 dataset, 21 chart, 2 dashboard |

Semua dijalankan oleh `scripts/verify.ps1` (ISSUE-014).

## 9. Risiko & mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Bind mount Windows + UID 501 | Hop tidak bisa menulis | gate Phase 0; fallback named volume |
| Hop Web WIP | GUI tidak lengkap | GUI opsional; XML + `hop-run` jalur utama |
| Superset lean image | tidak bisa connect PG | derived image + psycopg2 |
| Payload chart rapuh | provisioning gagal | pin versi; chart sederhana; ZIP backup |
| Nama produk ganda | dimensi tidak konsisten | aturan kanonik issue 009 |
| Postal ganda | join geo salah | geo key gabungan |
| Dataset kecil | "big data" terasa tipis | dokumentasikan arsitektur & strategi index |

## 10. Protokol eksekusi

1. Pilih issue dengan dependency `DONE`.
2. Baca `AGENTS.md`, issue, dan skill terkait.
3. Implementasi hanya file yang tercantum.
4. Jalankan verifikasi sampai lulus.
5. Perbarui `issues/README.md` dan commit.
6. Lanjut ke issue berikutnya.

Jika gagal 3×: status `BLOCKED`, tulis gejala + error + hipotesis.

## 11. Deliverable akhir

- [ ] Stack Docker berjalan (Postgres, Superset, Hop).
- [ ] 3 tabel staging terisi.
- [ ] 6 dimensi + 2 fact terisi dan tervalidasi.
- [ ] 4 reporting view.
- [ ] 21 chart dalam 2 dashboard.
- [ ] `verify.ps1` lulus.
- [ ] ZIP dashboard diekspor.
- [ ] Dokumentasi lengkap.

## 12. Asumsi

- Sumber data statis; full refresh dapat diterima.
- Satu environment lokal; tidak ada CI/CD.
- Bahasa dokumen Indonesia, identifier Inggris.
- Agent menulis XML Hop; GUI hanya untuk inspeksi.
