# ISSUE-007 — Workflow staging & audit

| Field | Value |
|---|---|
| Phase | 2 |
| Status | TODO |
| Depends on | 006 |
| Blocks | 008, 009, 010 |

## Context

Pipeline staging sudah ada, tetapi belum ada entry point yang melakukan truncate,
menetapkan batch, dan memvalidasi hasil. Workflow ini menjadi pola untuk workflow
berikutnya.

## Scope

**In:** workflow staging, set `BATCH_ID`, truncate, pemanggilan 3 pipeline, audit count.
**Out:** dimensi/fact, orchestrator utama.

## Files

- `hop/workflows/01_staging.hwf` (baru)
- `hop/pipelines/04_audit_stg.hpl` (baru, opsional bila audit dilakukan via SQL)

## Implementation Notes

- Action `Start` → `Set Variables` (`BATCH_ID` = `YYYYMMDDTHHMMSSZ`) →
  `SQL` truncate 3 tabel → 3× `PIPELINE` → audit → `Success`.
- Maksimum 15 action.
- Audit dapat berupa `SQL` action dengan blok `DO $$ ... RAISE EXCEPTION ... $$`
  yang memeriksa count 9.994 / 296 / 4.
- Log parameter di awal (`WRITE_TO_LOG`).
- Pipeline dipanggil dengan path `${PROJECT_HOME}/pipelines/...` dan meneruskan `BATCH_ID`.
- Wajib notepad + `run_configuration local`.

## Acceptance Criteria

- [ ] `01_staging.hwf` exit 0.
- [ ] Count staging sesuai setelah run.
- [ ] Dijalankan dua kali berturut-turut: count tetap sama (idempotent).
- [ ] `_batch_id` sama untuk semua baris dalam satu run.
- [ ] Audit gagal (exit ≠ 0) bila count dipaksa salah — uji dengan mengganti
      ekspektasi sementara di salinan workflow, bukan di file asli.

## Verification

```powershell
.\scripts\hop-run.ps1 -File workflows/01_staging.hwf
.\scripts\hop-run.ps1 -File workflows/01_staging.hwf
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT _batch_id, count(*) FROM stg.orders_raw GROUP BY 1;"
```

## Agent Prompt

> Kerjakan ISSUE-007. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Buat `01_staging.hwf` yang menetapkan `BATCH_ID`, truncate 3 tabel staging,
> menjalankan 3 pipeline staging, lalu mengaudit count. Pastikan rerun idempotent
> dan `_batch_id` konsisten. Patuhi STANDARDS untuk workflow (≤ 15 action, notepad,
> log parameter, run configuration `local`).

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(etl): add staging workflow with audit`.
