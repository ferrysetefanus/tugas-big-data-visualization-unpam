# ISSUE-019 — Synthetic data generator (BACKLOG)

| Field | Value |
|---|---|
| Phase | — |
| Status | BACKLOG |
| Depends on | — |
| Blocks | — |

## Context

Dataset asli hanya ±10 ribu baris. Jika suatu saat perlu demonstrasi volume,
generator ini dapat memperbesar data tanpa mengubah pipeline. **Tidak masuk jalur
kritis** dan tidak boleh dikerjakan sebelum issue 001–018 selesai.

## Scope

**In:** generator data sintetis deterministik + dokumentasi.
**Out:** perubahan pipeline produksi.

## Files

- `scripts/generate_synthetic.py` (baru)
- `docs/synthetic-data.md` (baru)

## Implementation Notes

- Input: `data/sample_-_superstore.xlsx`.
- Output: `data/synthetic/orders_<scale>x.xlsx` (jangan menimpa sumber).
- Scale default 10×, dukung 100×.
- Seed tetap (mis. 42) agar reproducible.
- Pertahankan distribusi kategori, region, ship mode, dan diskon.
- Geser tanggal per siklus agar tetap dalam rentang `dim_date`, atau perbarui
  `dim_date` secara eksplisit.
- Jangan commit output besar; tambahkan `data/synthetic/` ke `.gitignore`.

## Acceptance Criteria

- [ ] Script menghasilkan file dengan jumlah baris = 9.994 × scale.
- [ ] Dua run dengan seed sama menghasilkan checksum sama.
- [ ] Skema kolom identik dengan sumber.
- [ ] Output tidak menimpa `data/sample_-_superstore.xlsx`.
- [ ] Dokumentasi menjelaskan cara memakai dan dampaknya ke `dim_date`.

## Verification

```powershell
python scripts/generate_synthetic.py --scale 10 --seed 42
python scripts/generate_synthetic.py --scale 10 --seed 42
Get-ChildItem data/synthetic
```

## Agent Prompt

> Hanya kerjakan bila diminta. Buat generator deterministik yang memperbesar dataset
> tanpa mengubah sumber, dengan dokumentasi dan .gitignore. Jangan mengubah pipeline
> produksi.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] `issues/README.md` tetap `BACKLOG` sampai diminta.
