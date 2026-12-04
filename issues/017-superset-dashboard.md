# ISSUE-017 — Superset chart & dashboard

| Field | Value |
|---|---|
| Phase | 6 |
| Status | TODO |
| Depends on | 016 |
| Blocks | 018 |

## Context

Dataset siap. Issue ini membuat 21 chart dalam 2 dashboard, seluruhnya via REST,
plus filter native dan export ZIP.

## Scope

**In:** definisi 21 chart, 2 dashboard, layout, filter, export ZIP.
**Out:** perubahan view/ETL.

## Files

- `superset/assets/charts/*.json` (baru, 21 file)
- `superset/layout.py` (baru)
- `superset/bootstrap.py` (extend)
- `superset/assets/export/dashboards.zip` (hasil export)

## Daftar chart (21)

### Dashboard 1 — `shipping-operations` ("Operasional Pengiriman") — 11 chart
| # | Judul | Dataset | Tipe |
|---|---|---|---|
| 1 | Total Order | ship_line | big_number_total |
| 2 | Total Order Line | ship_line | big_number_total |
| 3 | Rata-rata Lead Time (hari) | ship_line | big_number_total |
| 4 | On-Time Rate | ship_line | big_number_total |
| 5 | Lead Time per Ship Mode (avg & P90) | ship_mode_stats | bar |
| 6 | Volume & Lead Time per Bulan | ship_line | line |
| 7 | On-Time Rate per Region | ship_line | bar |
| 8 | Lead Time per State (Top 15) | ship_line | table |
| 9 | Komposisi Ship Mode | ship_line | pie |
| 10 | Distribusi Lead Time | ship_line | histogram |
| 11 | P90 Lead Time per Region | ship_line | bar |

### Dashboard 2 — `sales-profit-context` ("Konteks Penjualan & Profit") — 10 chart
| # | Judul | Dataset | Tipe |
|---|---|---|---|
| 12 | Revenue | sales_line | big_number_total |
| 13 | Profit | sales_line | big_number_total |
| 14 | Margin % | sales_line | big_number_total |
| 15 | AOV | sales_line | big_number_total |
| 16 | Revenue & Profit per Bulan | sales_line | line |
| 17 | Profit per Sub-Category | sales_line | bar |
| 18 | Discount vs Margin | sales_line | scatter |
| 19 | Revenue per Segment | sales_line | bar |
| 20 | Top 10 Produk by Revenue | sales_line | table |
| 21 | Return Rate per Category | return_rate | bar |

Total = 21 chart (4 KPI card dihitung sebagai 4 chart).

## Implementation Notes

- Simpan parameter chart sebagai JSON di `superset/assets/charts/`.
- `params` dikirim sebagai **string JSON**.
- `datasource` = `"<dataset_id>__table"`.
- Judul chart Bahasa Indonesia; `slice_name` unik.
- Layout: grid 12 kolom, KPI card tinggi 25, chart tinggi 50.
- Filter native: date range + region + ship mode (dashboard 1);
  date range + region + category + segment (dashboard 2).
- Dashboard `published: true`, slug sesuai.
- Setelah selesai: export ZIP ke `superset/assets/export/dashboards.zip`.

## Acceptance Criteria

- [ ] 21 chart dibuat sesuai daftar (11 + 10).
- [ ] 2 dashboard ada, `published=true`.
- [ ] Semua chart terhubung ke dashboard (`slices` + `position_json`).
- [ ] Filter native berfungsi (mengubah angka).
- [ ] Tidak ada chart error "column not found".
- [ ] `bootstrap.py` idempotent (run 2×, tidak duplikat).
- [ ] ZIP export ada dan bisa di-import ulang.
- [ ] Screenshot/verifikasi UI: 2 dashboard dapat dibuka.

## Verification

```powershell
python superset/bootstrap.py
python superset/bootstrap.py

docker compose -f docker/docker-compose.yml exec superset superset export-dashboards -f /tmp/dashboards.zip
docker compose -f docker/docker-compose.yml cp superset:/tmp/dashboards.zip superset/assets/export/dashboards.zip
Get-Item superset/assets/export/dashboards.zip
```

Cek manual: buka `http://localhost:8088/dashboard/list/` dan pastikan 2 dashboard
tampil tanpa error.

## Agent Prompt

> Kerjakan ISSUE-017. Muat `references/superset-provisioning.md`. Buat definisi 21
> chart di `superset/assets/charts/`, perluas `bootstrap.py` untuk membuat chart dan
> 2 dashboard, susun layout 12 kolom, dan tambahkan filter native. Pastikan idempotent,
> tidak ada chart error, lalu ekspor ZIP ke `superset/assets/export/`.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(superset): provision dashboards and charts`.
