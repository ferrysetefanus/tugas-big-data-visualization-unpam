# Superstore Analytics Platform

Proyek big data analytics & visualization berbasis **Apache Hop → PostgreSQL → Apache Superset**, menggunakan dataset `data/sample_-_superstore.xlsx` (9.994 order line, 5.009 order, 2014–2017).

Fokus analitik: **operational / shipping performance** (lead time, SLA, on-time rate, ship mode) dengan satu halaman pendukung **Sales & Profit Context**.

## Stack

| Layer | Teknologi | Versi |
|---|---|---|
| ETL | Apache Hop (headless `hop-run`, XML ditulis agent) | 2.20.0 |
| GUI ETL (opsional) | Apache Hop Web | 2.20.0 |
| Database | PostgreSQL | 17.12 |
| Visualisasi | Apache Superset | 6.1.0 (derived image + psycopg2) |
| Runtime | Docker Compose | v2+ |

## Quick start

```powershell
# 1. Siapkan environment
Copy-Item docker/.env.example docker/.env
#    lalu isi semua CHANGE_ME

# 2. Jalankan Postgres + Superset
docker compose -f docker/docker-compose.yml up -d --build

# 3. Cek status
.\scripts\verify.ps1

# 4. Jalankan smoke test Hop
.\scripts\hop-run.ps1 -File pipelines/00_smoke_test.hpl

# 5. (Opsional) GUI Hop
docker compose -f docker/docker-compose.yml --profile gui up -d hop-web
#    buka http://localhost:8080/ui

# 6. Superset
#    buka http://localhost:8088  (kredensial dari docker/.env)
```

## Peta repo

```
AGENTS.md                  aturan wajib untuk agent AI
.agents/skills/            skill proyek (prosedur ETL/Superset)
docker/                    compose, env, image Superset, init Postgres
hop/                       project Hop: metadata, pipelines, workflows
sql/                       DDL, seed, view
scripts/                   wrapper PowerShell (hop-run, verify)
superset/                  aset & script provisioning (dibuat issue 016)
docs/                      development plan, arsitektur, data dictionary, runbook
issues/                    backlog eksekusi 001–019
data/                      sumber data (read-only, jangan diubah)
```

## Urutan eksekusi

Mulai dari [`issues/README.md`](issues/README.md). Jalur kritis: `001 → 002 → 003 → 004 → 005 → 006 → 007 → 008/009/010 → 011/012 → 013 → 014 → 015 → 016 → 017 → 018`.

## Dokumentasi

- [Development plan](docs/development-plan.md)
- [Arsitektur](docs/architecture.md)
- [Data dictionary](docs/data-dictionary.md)
- [Runbook](docs/runbook.md)
- [Aturan agent](AGENTS.md)
- [Skill proyek](.agents/skills/superstore-analytics/SKILL.md)

## Status

Scaffold Phase 0 tersedia. Seluruh issue berstatus `TODO` — lihat `issues/README.md` untuk papan status.
# tugas-big-data-visualization-unpam
