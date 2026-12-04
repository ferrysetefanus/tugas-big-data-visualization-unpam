# ISSUE-018 — Docs & handover

| Field | Value |
|---|---|
| Phase | 7 |
| Status | TODO |
| Depends on | 017 |
| Blocks | — |

## Context

Semua komponen sudah jadi. Issue ini memastikan dokumentasi sesuai kenyataan,
bukan sesuai rencana, dan proyek bisa dijalankan ulang dari nol.

## Scope

**In:** README, runbook, development plan status, ZIP backup, validasi fresh-run.
**Out:** perubahan arsitektur atau fitur baru.

## Files

- `README.md`
- `docs/runbook.md`
- `docs/development-plan.md`
- `issues/README.md`
- `superset/assets/export/dashboards.zip`

## Steps

1. Jalankan `.\scripts\verify.ps1` dan catat output aktual.
2. Bandingkan angka di `docs/` dengan hasil aktual (632 geo, 1.492 date, dll).
3. Perbarui status semua issue (kecuali 019 tetap `BACKLOG`).
4. Tambahkan bagian "Verified on <tanggal>" di runbook berisi versi image dan
   output ringkas verifikasi.
5. Pastikan ZIP dashboard ada dan ukurannya > 0.
6. Uji alur dari nol di volume bersih **hanya jika disetujui manusia**;
   jika tidak, tulis checklist yang belum diverifikasi sebagai catatan.

## Acceptance Criteria

- [ ] `.\scripts\verify.ps1` exit 0 dan outputnya ditempel di runbook.
- [ ] Tidak ada `TODO` di `issues/README.md` selain `BACKLOG` (019).
- [ ] README tidak lagi menyebut "scaffold" sebagai status akhir.
- [ ] Semua angka di dokumen konsisten (9.994 / 5.009 / 793 / 1.862 / 296 / 4 /
      632 / 1.492).
- [ ] ZIP dashboard ada, > 0 byte, dan berisi 2 dashboard.
- [ ] Runbook memuat troubleshooting yang benar-benar muncul selama pengerjaan.

## Verification

```powershell
.\scripts\verify.ps1
Select-String -Path issues/README.md -Pattern "\| TODO \|"
Get-Item superset/assets/export/dashboards.zip | Select-Object Length
Select-String -Path docs/*.md,README.md -Pattern "18 chart"   # harus kosong
```

## Agent Prompt

> Kerjakan ISSUE-018. Perbarui dokumentasi agar sesuai kondisi aktual: README,
> runbook (termasuk output verifikasi dan troubleshooting nyata), development plan,
> dan status issue. Ekspor ulang ZIP dashboard. Pastikan semua angka konsisten dan
> tidak ada TODO tersisa selain issue 019. Jangan mengubah kode produksi.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `docs: finalize runbook and handover`.
