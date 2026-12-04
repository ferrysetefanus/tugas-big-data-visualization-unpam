# Arsitektur — Superstore Analytics

## 1. Konteks

```mermaid
flowchart LR
    X[Excel sumber] -->|ExcelInput| S[stg schema]
    S -->|dimensi & fact| D[dwh schema]
    D -->|view| R[reporting schema]
    R -->|SQLAlchemy| SS[Superset]
    SS --> U[Browser]
    H[Hop XML] -.->|hop-run| S
    H -.->|hop-run| D
```

## 2. Container & port

| Service | Image | Port host | Profil | Fungsi |
|---|---|---|---|---|
| `postgres` | `postgres:17.12` | 5432 | default | metadata + DWH |
| `redis` | `redis:7` | — | default | cache Superset |
| `superset-init` | build `docker/superset` | — | default | migrasi + admin |
| `superset` | build `docker/superset` | 8088 | default | UI/API |
| `hop` | `apache/hop:2.20.0` | — | `etl` | eksekusi pipeline |
| `hop-web` | `apache/hop-web:2.20.0` | 8080 | `gui` | GUI opsional |

```mermaid
flowchart TB
    subgraph Docker
        PG[(postgres:17)]
        RD[(redis:7)]
        SI[superset-init]
        SU[superset:8088]
        HP[hop]
        HW[hop-web:8080]
    end
    HP --> PG
    HW --> PG
    SU --> PG
    SU --> RD
    SI --> PG
```

## 3. Database

Satu instance, dua database:

| Database | Owner | Isi |
|---|---|---|
| `superset_meta` | `superset` | metadata Superset (chart, dashboard, user) |
| `superstore_dwh` | `dwh` | `stg`, `dwh`, `reporting` |

Pemisahan ini mencegah query dashboard menyentuh metadata dan memudahkan backup terpisah.

## 4. Lapisan data

```
stg.orders_raw        stg.returns_raw        stg.people_raw
        │                     │                     │
        ▼                     ▼                     ▼
  dim_customer          fact_returns         dim_region_manager
  dim_product                                  dim_geo
  dim_date ─────────────────────────────────► fact_sales
  dim_ship_mode
        │
        ▼
  reporting.vw_ship_line / vw_ship_mode_stats /
  vw_sales_line / vw_return_rate
```

## 5. Alur eksekusi

```mermaid
sequenceDiagram
    participant A as Agent/User
    participant H as hop-run
    participant P as Postgres
    A->>H: hop-run workflows/main.hwf
    H->>P: TRUNCATE fact, dim, stg
    H->>P: load stg (3 pipeline)
    H->>P: load dims (3 pipeline)
    H->>P: load facts (2 pipeline)
    H->>P: validasi count
    A->>P: verify.ps1 assertions
    A->>Superset: bootstrap REST
```

`main.hwf` adalah satu-satunya entry point resmi.

## 6. Keputusan desain (ADR)

| # | Keputusan | Alternatif | Alasan |
|---|---|---|---|
| 1 | Star schema | OBT / snowflake | grain jelas, mudah divalidasi, melatih modeling |
| 2 | Full refresh idempotent | incremental / SCD2 | data statis; incremental tidak dapat diverifikasi |
| 3 | Staging all-text | typed staging | audit & isolasi error ekstraksi |
| 4 | Surrogate identity | hash key | native DB, sederhana, deterministik dengan sort |
| 5 | `fact_returns` terpisah | flag di `fact_sales` | grain berbeda (order vs line) |
| 6 | Geo key `(city,state,postal)` | canonical postal | tidak membuang 4.327 baris informasi |
| 7 | Produk kanonik earliest | most frequent | deterministik dan dapat diaudit |
| 8 | SLA di `dim_ship_mode` | hardcode | konfigurasi dapat diubah tanpa ETL |
| 9 | Superset REST provisioning | manual UI | reproducible, bisa dijalankan agent |
| 10 | Satu Postgres, dua DB | dua container | hemat resource, pola resmi Superset |
| 11 | Hop XML + `hop-run` | GUI | agent dapat menulis & memverifikasi |
| 12 | PowerShell scripts | Makefile | native Windows, tanpa dependensi |

## 7. Keamanan

- Kredensial hanya di `docker/.env` (gitignored) dan environment container.
- Tidak ada password di XML/SQL/script yang di-commit.
- Superset admin dibuat dari environment, bukan hardcode.
- Port DB diekspos ke host untuk development; di produksi hapus mapping.
- Role `dwh` hanya memiliki akses ke `superstore_dwh`.

## 8. Performa

Data kecil (±10 ribu baris). Optimasi yang tetap dilakukan:

- Index pada kolom filter Superset: `order_date_key`, `ship_mode_key`, `geo_key`,
  `product_key`, `customer_key`.
- View memakai kolom eksplisit (tidak ada `SELECT *`).
- Pre-agregasi P90 di `vw_ship_mode_stats` agar chart tidak menghitung ulang.
- `work_mem` default cukup; tidak ada tuning khusus.

## 9. Mode kegagalan

| Kegagalan | Deteksi | Dampak | Pemulihan |
|---|---|---|---|
| Postgres belum siap | healthcheck | init gagal | `docker compose up -d` ulang |
| Superset init gagal | log `superset-init` | UI tidak naik | baca log, perbaiki env, recreate |
| Hop tidak bisa tulis mount | smoke test gagal | ETL gagal | perbaiki permission / volume |
| Pipeline salah cast | row count/DQ | data kotor | perbaiki transform, rerun full |
| Key lookup NULL | assertion | fact tidak lengkap | perbaiki dimensi dulu |
| Provisioning chart gagal | REST 4xx | dashboard kurang | perbaiki payload, ulangi (idempotent) |

## 10. Batasan

- Tidak ada scheduler produksi; eksekusi manual/agent.
- Tidak ada HA, replikasi, atau backup otomatis.
- Tidak ada data historis SCD; setiap run menimpa.
- GUI Hop Web berstatus WIP dan bukan jalur kritis.
