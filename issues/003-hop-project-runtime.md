# ISSUE-003 — Hop project runtime & permission gate

| Field | Value |
|---|---|
| Phase | 0 |
| Status | TODO |
| Depends on | 002 |
| Blocks | 004 |

## Context

Project Hop sudah punya `project-config.json`, koneksi `postgres`, dan
`pipelines/00_smoke_test.hpl`. Belum dibuktikan bahwa `hop-run` bisa memuat project,
menulis ke mount Windows, dan terhubung ke database.

Issue ini adalah **gate** untuk risiko bind mount UID 501.

## Scope

**In:** smoke test, uji tulis mount, pipeline cek koneksi database, perbaikan wrapper.
**Out:** pipeline staging/dimensi/fact.

## Files

- `scripts/hop-run.ps1` (perbaikan bila perlu)
- `hop/pipelines/00_smoke_test.hpl` (perbaikan bila perlu)
- `hop/pipelines/00_db_check.hpl` (baru)

## Steps

1. Jalankan `.\scripts\hop-run.ps1 -File pipelines/00_smoke_test.hpl`.
2. Uji tulis mount dari container `hop`.
3. Buat `00_db_check.hpl`: `TableInput` `SELECT 1 AS ok` dengan koneksi `postgres`,
   lalu `WriteToLog`.
4. Jalankan dan pastikan log memuat `ok=1`.
5. Bila permission gagal, dokumentasikan workaround di `docs/runbook.md` §6 dan
   update issue.

## Acceptance Criteria

- [ ] Smoke test exit code 0 dan log memuat `Smoke test OK`.
- [ ] Container `hop` dapat membuat dan menghapus file di `/files`.
- [ ] `00_db_check.hpl` exit code 0 dan log memuat `ok=1`.
- [ ] Tidak ada path absolut di pipeline (selain `${PROJECT_HOME}`).
- [ ] `docker compose --profile etl config` valid.

## Verification

```powershell
.\scripts\hop-run.ps1 -File pipelines/00_smoke_test.hpl
docker compose -f docker/docker-compose.yml --profile etl run --rm --entrypoint sh hop `
  -c "touch /files/.write-test && rm /files/.write-test && echo WRITE_OK"
.\scripts\hop-run.ps1 -File pipelines/00_db_check.hpl
docker compose -f docker/docker-compose.yml --profile etl config | Out-Null
```

## Agent Prompt

> Kerjakan ISSUE-003. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Jalankan smoke test, uji tulis ke `/files`, lalu buat `00_db_check.hpl` yang membaca
> `SELECT 1 AS ok` dari koneksi `postgres` dan menuliskannya ke log. Patuhi STANDARDS
> (notepad, layout 32px, nama transform ≤ 20 karakter). Jika mount gagal, jangan
> mengubah arsitektur; dokumentasikan workaround di runbook dan tandai BLOCKED bila
> tidak dapat diselesaikan.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(hop): verify runtime and database connectivity`.
