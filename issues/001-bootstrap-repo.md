# ISSUE-001 — Repo bootstrap & git

| Field | Value |
|---|---|
| Phase | 0 |
| Status | TODO |
| Depends on | — |
| Blocks | 002, 003, 004 |

## Context

Scaffold repo sudah tersedia: `README.md`, `AGENTS.md`, `docker/`, `hop/`, `sql/`,
`scripts/`, `docs/`, `issues/`, `data/`. Repo belum berupa git repository, sehingga
perubahan XML Hop tidak punya rollback point.

## Scope

**In:** inisialisasi git, verifikasi struktur, pastikan secret tidak ter-track, commit awal.
**Out:** build image, menjalankan pipeline, perubahan isi file.

## Files

- `.gitignore` (verifikasi)
- `.gitattributes` (verifikasi)
- seluruh repo (commit)

## Steps

1. `git init -b main`
2. Pastikan `docker/.env` **tidak ada** atau tidak ter-track.
3. `git add -A`
4. Periksa `git status` — tidak boleh ada `.env`, log, atau file > 5 MB selain Excel.
5. Commit awal: `chore(repo): initialize project scaffold`.

## Acceptance Criteria

- [ ] `git rev-parse --is-inside-work-tree` mengembalikan `true`.
- [ ] Branch aktif `main`.
- [ ] `docker/.env` tidak ada di `git ls-files`.
- [ ] Ada minimal satu commit.
- [ ] Semua folder (`docker`, `hop`, `sql`, `scripts`, `docs`, `issues`,
      `.agents/skills`) ada di repo.
- [ ] `data/sample_-_superstore.xlsx` tetap ada dan tidak berubah (cek ukuran 1.337.506 byte).

## Verification

```powershell
git rev-parse --is-inside-work-tree
git branch --show-current
git log --oneline -1
git ls-files | Select-String -Pattern "docker/\.env$"   # harus kosong
(Get-Item data/sample_-_superstore.xlsx).Length          # 1337506
```

## Agent Prompt

> Kerjakan ISSUE-001 di repo ini. Baca `AGENTS.md` dan file issue. Inisialisasi git pada
> branch `main`, verifikasi struktur folder dan `.gitignore`, pastikan `docker/.env` tidak
> ter-track, lalu buat commit awal. Jangan mengubah isi file selain yang diperlukan.
> Jalankan semua perintah verifikasi dan laporkan hasilnya.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui menjadi `DONE`.
- [ ] Commit dibuat.
