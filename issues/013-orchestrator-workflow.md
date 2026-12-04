# ISSUE-013 — Orchestrator `main.hwf`

| Field | Value |
|---|---|
| Phase | 4 |
| Status | TODO |
| Depends on | 011, 012 |
| Blocks | 014 |

## Context

Semua pipeline sudah ada, tetapi belum ada satu entry point yang menjalankan
seluruh alur secara berurutan dan berhenti bila ada kegagalan. `main.hwf` menjadi
kontrak operasional (dipakai `verify.ps1` dan runbook).

## Scope

**In:** `main.hwf`, sub-workflow dimensi dan fact, truncate terpusat, logging.
**Out:** validasi DQ menyeluruh (014), view (015).

## Files

- `hop/workflows/main.hwf` (baru)
- `hop/workflows/02_dimensions.hwf` (baru)
- `hop/workflows/03_facts.hwf` (baru)

Nama entry point **`main.hwf`** (dipakai `scripts/verify.ps1` dan runbook).

## Implementation Notes

Urutan `main.hwf`:
1. `Start`
2. `WRITE_TO_LOG` — log `BATCH_ID`
3. `Set Variables` — `BATCH_ID`
4. `SQL` — truncate fact + dimensi + staging (satu script multi-statement)
5. `WORKFLOW` — `01_staging.hwf` (meneruskan `BATCH_ID`)
6. `WORKFLOW` — `02_dimensions.hwf`
7. `WORKFLOW` — `03_facts.hwf`
8. `WRITE_TO_LOG` — ringkasan sukses
9. `Success` / `Abort`

- Maksimum 15 action per workflow.
- Evaluasi hop: lanjut hanya jika `True`; kegagalan harus menuju `Abort`.
- `02_dimensions.hwf`: 3 pipeline (date, customer/product, geo/ship/region) — 5 action.
- `03_facts.hwf`: 2 pipeline — 4 action.
- Jangan menduplikasi truncate di sub-workflow.

## Acceptance Criteria

- [ ] Satu perintah `.\scripts\hop-run.ps1 -File workflows/main.hwf` menjalankan
      seluruh alur dan exit 0.
- [ ] Semua count akhir sesuai kontrak data.
- [ ] Dijalankan dua kali berturut-turut: hasil identik (idempotent).
- [ ] Jika satu pipeline gagal, workflow berhenti dan exit ≠ 0 (uji dengan
      mengubah sementara nama file di salinan, lalu kembalikan).
- [ ] `BATCH_ID` sama di `stg` dan `fact` dalam satu run.
- [ ] Tidak ada truncate di sub-workflow.

## Verification

```powershell
.\scripts\hop-run.ps1 -File workflows/main.hwf
.\scripts\hop-run.ps1 -File workflows/main.hwf
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT count(*) FROM dwh.fact_sales;
   SELECT count(*) FROM dwh.fact_returns;
   SELECT count(DISTINCT _batch_id) FROM dwh.fact_sales;"
```

## Agent Prompt

> Kerjakan ISSUE-013. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Buat orchestrator `main.hwf` plus sub-workflow dimensi dan fact. Truncate hanya di
> orchestrator. Pastikan kegagalan menghentikan alur dengan exit ≠ 0, `BATCH_ID`
> diteruskan, dan rerun idempotent. Sesuaikan `scripts/verify.ps1`/runbook bila nama
> file berbeda.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(etl): add end-to-end orchestrator`.
