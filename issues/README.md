# Issues — Superstore Analytics

Backlog eksekusi untuk agent AI. Satu issue = satu sesi kerja.

> **GitHub Issues:** https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues
> **Epic tracking:** [#39](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/39)
>
> Seluruh issue 001–019 sudah dipublikasikan ke GitHub. Setiap issue GitHub memuat
> konteks, file, acceptance criteria, verification, dan kontrak eksekusi agent.
> Nomor GitHub **tidak sama** dengan ID lokal; gunakan kolom **GitHub** pada index.
> Issue #1–#19 adalah publikasi lama yang sudah ditutup sebagai duplikat; issue aktif ada di #20–#38.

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

### Alur via GitHub

1. Buka Epic [#39](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/39)
   untuk melihat urutan fase dan checklist.
2. Filter issue siap kerja:

   ```powershell
   gh issue list --label "status:todo"
   gh issue list --label "phase-0" --label "status:todo"
   ```

3. Baca body issue; dependency ada di blok atas (`Depends on` / `Blocks`).
4. Pindahkan label status saat mulai:

   ```powershell
   gh issue edit <nomor> --remove-label status:todo --add-label status:in-progress
   ```

5. Implementasi, jalankan **Verification**, tempel output di komentar, centang AC,
   lalu tutup issue.
6. Jika gagal 3×: `gh issue edit <nomor> --add-label status:blocked` dan tulis
   komentar **Blocker**.
7. Sinkronkan tabel index ini setelah status berubah.

> `gh` sudah terpasang. Jika sesi baru belum terautentikasi, jalankan `gh auth login`
> sekali.

## Index

| ID | Judul | Phase | Depends | Status | GitHub |
|---|---|---|---|---|---|
| [001](001-bootstrap-repo.md) | Repo bootstrap & git | 0 | — | DONE | [#20](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/20) |
| [002](002-docker-compose-core.md) | Docker Compose core | 0 | 001 | DONE | [#21](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/21) |
| [003](003-hop-project-runtime.md) | Hop project runtime & permission gate | 0 | 002 | DONE | [#22](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/22) |
| [004](004-profiling-data-dictionary.md) | Profiling & data dictionary | 1 | 003 | TODO | [#23](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/23) |
| [005](005-ddl-schemas.md) | DDL `stg` + `dwh` | 1 | 004 | TODO | [#24](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/24) |
| [006](006-staging-excel-to-postgres.md) | Pipeline Excel → `stg` | 2 | 005 | TODO | [#25](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/25) |
| [007](007-staging-workflow-audit.md) | Workflow staging & audit | 2 | 006 | TODO | [#26](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/26) |
| [008](008-dim-date.md) | `dim_date` | 3 | 007 | TODO | [#27](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/27) |
| [009](009-dim-customer-product.md) | `dim_customer` + `dim_product` | 3 | 007 | TODO | [#28](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/28) |
| [010](010-dim-geo-ship-region.md) | `dim_geo` + `dim_ship_mode` + `dim_region_manager` | 3 | 007 | TODO | [#29](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/29) |
| [011](011-fact-sales.md) | `fact_sales` | 4 | 009, 010 | TODO | [#30](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/30) |
| [012](012-fact-returns.md) | `fact_returns` | 4 | 007 | TODO | [#31](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/31) |
| [013](013-orchestrator-workflow.md) | Orchestrator `main.hwf` | 4 | 011, 012 | TODO | [#32](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/32) |
| [014](014-data-quality-verification.md) | Data quality & `verify.ps1` | 5 | 013 | TODO | [#33](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/33) |
| [015](015-reporting-views.md) | Reporting views | 5 | 014 | TODO | [#34](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/34) |
| [016](016-superset-datasource-dataset.md) | Superset datasource & dataset | 6 | 015 | TODO | [#35](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/35) |
| [017](017-superset-dashboard.md) | Superset chart & dashboard | 6 | 016 | TODO | [#36](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/36) |
| [018](018-docs-handover.md) | Docs & handover | 7 | 017 | TODO | [#37](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/37) |
| [019](019-synthetic-data-generator.md) | Synthetic data generator | — | — | BACKLOG | [#38](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/38) |

Epic tracking: [#39](https://github.com/ferrysetefanus/tugas-big-data-visualization-unpam/issues/39).

## Dependency graph

```
001 → 002 → 003 → 004 → 005 → 006 → 007 ─┬→ 008 ─┐
                                           ├→ 009 ─┼→ 011 ─┐
                                           └→ 010 ─┘        ├→ 013 → 014 → 015 → 016 → 017 → 018
                                                012 ────────┘
019 (backlog)
```

## Label GitHub

| Label | Arti |
|---|---|
| `ai-agent` | Issue dapat dieksekusi agent AI end-to-end |
| `phase-0` … `phase-7` | Fase eksekusi; cocok dengan milestone |
| `status:todo` | Siap dikerjakan bila dependency selesai |
| `status:in-progress` | Sedang dikerjakan |
| `status:blocked` | Butuh keputusan/manusia |
| `status:done` | AC + verifikasi lulus |
| `status:backlog` | Opsional, di luar jalur kritis |
| `type:*` | Jenis pekerjaan (`infra`, `etl`, `sql`, `data-quality`, `superset`, `docs`) |
| `epic` | Tracking issue lintas fase |

## Aturan update

- Hanya ubah baris issue yang dikerjakan; jangan mengubah issue lain.
- Jangan menandai `DONE` tanpa menjalankan verifikasi.
- Jika `BLOCKED`, tambahkan bagian `## Blocker` di file issue terkait.
- Jangan menghapus issue; pindahkan ke `BACKLOG` bila ditunda.
