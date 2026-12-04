# ISSUE-016 — Superset datasource & dataset

| Field | Value |
|---|---|
| Phase | 6 |
| Status | TODO |
| Depends on | 015 |
| Blocks | 017 |

## Context

View sudah siap. Superset harus dikonfigurasi sepenuhnya lewat REST API agar
reproducible dan dapat dijalankan agent tanpa klik UI.

## Scope

**In:** client REST (stdlib), koneksi database, 4 dataset, refresh kolom.
**Out:** chart dan dashboard (017).

## Files

- `superset/client.py` (baru)
- `superset/bootstrap.py` (baru)
- `superset/README.md` (baru)

## Implementation Notes

- Gunakan **Python stdlib** (`urllib.request`, `json`) — jangan menambah dependency.
- Baca kredensial dari `docker/.env` (parser sederhana `KEY=VALUE`).
- Login: `POST /api/v1/security/login`, simpan bearer token.
- Database: nama `Superstore DWH`, URI
  `postgresql://dwh:<password>@postgres:5432/superstore_dwh`.
  Host `postgres` (nama service), bukan `localhost`.
- Dataset: `ship_line`, `ship_mode_stats`, `sales_line`, `return_rate`,
  schema `reporting`, database id hasil langkah sebelumnya.
- Idempotent: cari berdasarkan nama dulu; `PUT` bila ada, `POST` bila belum.
- Refresh kolom setelah create/update.
- Cetak ringkasan ID ke stdout.

## Acceptance Criteria

- [ ] `python superset/bootstrap.py` exit 0.
- [ ] Dijalankan dua kali: tidak membuat duplikat, ID stabil.
- [ ] `GET /api/v1/database/` memuat `Superstore DWH`.
- [ ] 4 dataset ada dan menunjuk ke view yang benar.
- [ ] Setiap dataset memiliki kolom yang sesuai (bukan kosong).
- [ ] Tidak ada kredensial yang tercetak di log.

## Verification

```powershell
python superset/bootstrap.py
python superset/bootstrap.py

docker compose -f docker/docker-compose.yml exec -T superset python -c @"
import json, urllib.request
req = urllib.request.Request('http://localhost:8088/api/v1/dataset/')
print('butuh token; gunakan client.py')
"@

docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT table_name FROM information_schema.views WHERE table_schema='reporting';"
```

## Agent Prompt

> Kerjakan ISSUE-016. Buat `superset/client.py` dan `superset/bootstrap.py` memakai
> stdlib Python untuk login, membuat koneksi database `Superstore DWH`, lalu 4 dataset
> dari schema `reporting`. Script harus idempotent, membaca kredensial dari
> `docker/.env`, dan tidak mencetak password. Verifikasi dengan menjalankan dua kali
> dan memeriksa daftar dataset via API.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(superset): bootstrap datasource and datasets`.
