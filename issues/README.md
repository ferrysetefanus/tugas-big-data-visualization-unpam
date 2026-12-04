# Issues — Superstore Analytics

Backlog eksekusi untuk agent AI. Satu issue = satu sesi kerja.

## Status

| Status | Arti |
|---|---|
| `TODO` | siap dikerjakan bila dependency `DONE` |
| `IN_PROGRESS` | sedang dikerjakan |
| `BLOCKED` | butuh keputusan/manusia; lihat bagian Blocker |
| `DONE` | AC + verifikasi lulus |
| `BACKLOG` | opsional, tidak masuk jalur kritis |

## Cara mengeksekusi

1. Pilih issue dengan semua dependency `DONE`.
2. Baca `AGENTS.md`, file issue, dan skill terkait.
3. Ubah status di tabel ini menjadi `IN_PROGRESS`.
4. Implementasi hanya file di bagian **Files**.
5. Jalankan **Verification** sampai exit code 0.
6. Ubah status menjadi `DONE` (atau `BLOCKED` + bagian Blocker).
7. Commit: `feat(scope): ...` / `fix(scope): ...`.

## Index

| ID | Judul | Phase | Depends | Status |
|---|---|---|---|---|
| [001](001-bootstrap-repo.md) | Repo bootstrap & git | 0 | — | TODO |
| [002](002-docker-compose-core.md) | Docker Compose core | 0 | 001 | TODO |
| [003](003-hop-project-runtime.md) | Hop project runtime & permission gate | 0 | 002 | TODO |
| [004](004-profiling-data-dictionary.md) | Profiling & data dictionary | 1 | 003 | TODO |
| [005](005-ddl-schemas.md) | DDL `stg` + `dwh` | 1 | 004 | TODO |
| [006](006-staging-excel-to-postgres.md) | Pipeline Excel → `stg` | 2 | 005 | TODO |
| [007](007-staging-workflow-audit.md) | Workflow staging & audit | 2 | 006 | TODO |
| [008](008-dim-date.md) | `dim_date` | 3 | 007 | TODO |
| [009](009-dim-customer-product.md) | `dim_customer` + `dim_product` | 3 | 007 | TODO |
| [010](010-dim-geo-ship-region.md) | `dim_geo` + `dim_ship_mode` + `dim_region_manager` | 3 | 007 | TODO |
| [011](011-fact-sales.md) | `fact_sales` | 4 | 009, 010 | TODO |
| [012](012-fact-returns.md) | `fact_returns` | 4 | 007 | TODO |
| [013](013-orchestrator-workflow.md) | Orchestrator `main.hwf` | 4 | 011, 012 | TODO |
| [014](014-data-quality-verification.md) | Data quality & `verify.ps1` | 5 | 013 | TODO |
| [015](015-reporting-views.md) | Reporting views | 5 | 014 | TODO |
| [016](016-superset-datasource-dataset.md) | Superset datasource & dataset | 6 | 015 | TODO |
| [017](017-superset-dashboard.md) | Superset chart & dashboard | 6 | 016 | TODO |
| [018](018-docs-handover.md) | Docs & handover | 7 | 017 | TODO |
| [019](019-synthetic-data-generator.md) | Synthetic data generator | — | — | BACKLOG |

## Dependency graph

```
001 → 002 → 003 → 004 → 005 → 006 → 007 ─┬→ 008 ─┐
                                           ├→ 009 ─┼→ 011 ─┐
                                           └→ 010 ─┘        ├→ 013 → 014 → 015 → 016 → 017 → 018
                                                012 ────────┘
019 (backlog)
```

## Aturan update

- Hanya ubah baris issue yang dikerjakan; jangan mengubah issue lain.
- Jangan menandai `DONE` tanpa menjalankan verifikasi.
- Jika `BLOCKED`, tambahkan bagian `## Blocker` di file issue terkait.
- Jangan menghapus issue; pindahkan ke `BACKLOG` bila ditunda.
