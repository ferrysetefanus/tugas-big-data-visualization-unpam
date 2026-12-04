# Superset Provisioning Reference

Semua provisioning lewat REST API Superset **6.1.0**. Tidak ada pembuatan manual
di UI untuk aset yang di-version-control.

Base URL: `http://localhost:8088`
Script: `superset/bootstrap.py` (dibuat ISSUE-016).

## 1. Autentikasi

```python
POST /api/v1/security/login
{"username": "...", "password": "...", "provider": "db", "refresh": true}
# → {"access_token": "..."}
```

Header berikutnya: `Authorization: Bearer <access_token>`.

Untuk request berbasis cookie (bukan bearer), ambil CSRF:

```python
GET /api/v1/security/csrf_token/
Header: X-CSRFToken: <token>
```

Bearer token tidak memerlukan CSRF. Gunakan bearer.

## 2. Urutan provisioning

```
database → dataset → chart → dashboard → export ZIP
```

Jangan membuat chart sebelum dataset ada. Jangan membuat dashboard sebelum chart ada.

## 3. Database connection

```python
POST /api/v1/database/
{
  "database_name": "Superstore DWH",
  "sqlalchemy_uri": "postgresql://dwh:<password>@postgres:5432/superstore_dwh",
  "engine": "postgresql",
  "expose_in_sqllab": true,
  "allow_run_async": false
}
```

- Host **`postgres`** (nama service compose), bukan `localhost`.
- Cek duplikat: `GET /api/v1/database/` lalu filter `database_name`.
- Update: `PUT /api/v1/database/<id>`.

## 4. Dataset

```python
POST /api/v1/dataset/
{
  "database": <database_id>,
  "schema": "reporting",
  "table_name": "vw_ship_line"
}
```

Dataset yang dibutuhkan:

| Dataset | View |
|---|---|
| `ship_line` | `reporting.vw_ship_line` |
| `ship_mode_stats` | `reporting.vw_ship_mode_stats` |
| `sales_line` | `reporting.vw_sales_line` |
| `return_rate` | `reporting.vw_return_rate` |

Setelah dataset dibuat, `GET /api/v1/dataset/<id>` untuk memastikan kolom terbaca.
Refresh kolom: `PUT /api/v1/dataset/<id>/refresh`.

## 5. Chart

```python
POST /api/v1/chart/
{
  "slice_name": "Rata-rata Lead Time per Ship Mode",
  "viz_type": "bar",
  "datasource": "<dataset_id>__table",
  "params": json.dumps({
      "viz_type": "bar",
      "metrics": ["avg_lead_time"],
      "groupby": ["ship_mode"],
      "adhoc_filters": [],
      "time_range": "No filter",
      "row_limit": 100
  })
}
```

Catatan:
- `datasource` = `"<id>__table"`.
- `params` adalah **string JSON**, bukan objek.
- Simpan definisi chart di `superset/assets/charts/*.json` agar bisa di-review.
- Idempotensi: `GET /api/v1/chart/?q=(filters:...)` atau tarik semua lalu cocokkan
  `slice_name`; `PUT /api/v1/chart/<id>` bila sudah ada.

### Tipe chart yang dipakai

| Kebutuhan | `viz_type` |
|---|---|
| KPI card | `big_number_total` |
| Bar | `bar` |
| Line / dual axis | `line` atau `mixed_timeseries` |
| Pie | `pie` |
| Tabel | `table` |
| Scatter | `scatter` |
| Histogram | `histogram` |

## 6. Dashboard

```python
POST /api/v1/dashboard/
{
  "dashboard_title": "Shipping Operations",
  "slug": "shipping-operations",
  "published": true
}
```

Hubungkan chart:

```python
PUT /api/v1/dashboard/<id>
{"slices": [<chart_id_1>, <chart_id_2>, ...]}
```

Layout memakai `position_json`. Struktur minimum:

```json
{
  "DASHBOARD_VERSION_KEY": "v2",
  "ROOT_ID": {"type": "ROOT", "id": "ROOT_ID", "children": ["GRID_ID"]},
  "GRID_ID": {"type": "GRID", "id": "GRID_ID", "children": ["ROW-1"], "parents": ["ROOT_ID"]},
  "HEADER_ID": {"type": "HEADER", "id": "HEADER_ID", "meta": {"text": "Shipping Operations"}},
  "ROW-1": {"type": "ROW", "id": "ROW-1", "children": ["CHART-1"], "parents": ["ROOT_ID", "GRID_ID"]},
  "CHART-1": {
    "type": "CHART", "id": "CHART-1", "children": [],
    "meta": {"chartId": 101, "width": 4, "height": 50},
    "parents": ["ROOT_ID", "GRID_ID", "ROW-1"]
  }
}
```

Gunakan helper Python untuk menghasilkan grid 12 kolom; jangan menulis manual
per chart. Chart baru harus muncul di `slices` **dan** `position_json`.

## 7. Export & import ZIP

```bash
docker compose exec superset superset export-dashboards -f /tmp/dashboards.zip
docker compose cp superset:/tmp/dashboards.zip superset/assets/export/dashboards.zip
```

Import:

```bash
docker compose cp superset/assets/export/dashboards.zip superset:/tmp/dashboards.zip
docker compose exec superset superset import-dashboards -p /tmp/dashboards.zip -u admin
```

`import-dashboards` memakai `overwrite=True`. Export ZIP adalah backup resmi;
simpan di `superset/assets/export/`.

## 8. Verifikasi

```python
GET /api/v1/database/        # ada "Superstore DWH"
GET /api/v1/dataset/         # 4 dataset
GET /api/v1/chart/           # 21 chart
GET /api/v1/dashboard/       # 2 dashboard
```

Cek juga di UI: chart tidak menampilkan error, filter mengubah angka.

## 9. Pitfall

| Gejala | Penyebab | Solusi |
|---|---|---|
| `psycopg2` tidak ditemukan | memakai image `6.1.0` lean | pakai image hasil `docker/superset/Dockerfile` |
| Database connection gagal | host `localhost` | pakai `postgres` |
| `401` setelah restart | `SUPERSET_SECRET_KEY` berubah | pin secret di `.env` |
| Chart error "column not found" | dataset belum refresh | `PUT /dataset/<id>/refresh` |
| Dashboard kosong | chart belum masuk `slices` | update `slices` + `position_json` |
| Layout berantakan | key position tidak unik | generate UUID deterministik per chart |
| Import ZIP gagal | versi Superset beda | samakan versi & `SECRET_KEY` |
