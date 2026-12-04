# Runbook — Superstore Analytics

## 1. Prasyarat

| Kebutuhan | Versi |
|---|---|
| Windows | 10/11 |
| Docker Desktop | WSL2 backend |
| Docker Compose | v2+ |
| PowerShell | 5.1+ |
| RAM bebas | ≥ 6 GB |

Java di host **tidak dibutuhkan**; Hop berjalan di container (Java 21).

## 2. Setup pertama kali

```powershell
Copy-Item docker/.env.example docker/.env
# edit docker/.env, ganti semua CHANGE_ME
# generate secret:
#   openssl rand -hex 32

docker compose -f docker/docker-compose.yml up -d --build
docker compose -f docker/docker-compose.yml ps
```

Tunggu hingga `superstore-postgres` healthy dan `superstore-superset` healthy
(bisa 1–2 menit pada run pertama).

Buat skema (biasanya sudah otomatis dari init container; jalankan ini hanya bila perlu):

```powershell
Get-Content sql/00_schemas.sql -Raw | docker compose -f docker/docker-compose.yml exec -T postgres `
  psql -U dwh -d superstore_dwh -v ON_ERROR_STOP=1
```

Smoke test:

```powershell
.\scripts\hop-run.ps1 -File pipelines/00_smoke_test.hpl
```

Terapkan DDL dan view (tersedia setelah ISSUE-005 dan ISSUE-015):

```powershell
.\scripts\apply-ddl.ps1
.\scripts\apply-views.ps1
```

Harus muncul `Smoke test OK` dan exit code 0.

## 3. Operasi harian

### Menjalankan ETL penuh

```powershell
.\scripts\hop-run.ps1 -File workflows/main.hwf
```

Workflow melakukan: truncate → staging → dimensi → fact → validasi.

### Verifikasi

```powershell
.\scripts\verify.ps1
```

Atau tanpa ETL:

```powershell
.\scripts\verify.ps1 -SkipEtl
```

### Akses database

```powershell
docker compose -f docker/docker-compose.yml exec postgres `
  psql -U dwh -d superstore_dwh
```

Query cepat:

```sql
SELECT count(*) FROM stg.orders_raw;
SELECT count(*) FROM dwh.fact_sales;
SELECT ship_mode, avg(lead_time_days) FROM dwh.fact_sales f
JOIN dwh.dim_ship_mode s USING (ship_mode_key) GROUP BY 1;
```

### Superset

- URL: `http://localhost:8088`
- User/password: `SUPERSET_ADMIN_USERNAME` / `SUPERSET_ADMIN_PASSWORD` di `docker/.env`

Provisioning aset:

```powershell
python superset/bootstrap.py
```

### GUI Hop (opsional)

```powershell
docker compose -f docker/docker-compose.yml --profile gui up -d hop-web
# http://localhost:8080/ui
```

Hentikan:

```powershell
docker compose -f docker/docker-compose.yml --profile gui stop hop-web
```

## 4. Start / stop

```powershell
# start
docker compose -f docker/docker-compose.yml up -d

# stop (data tetap)
docker compose -f docker/docker-compose.yml down

# restart satu service
docker compose -f docker/docker-compose.yml restart superset
```

**Jangan** memakai `down -v` kecuali ingin menghapus semua data.

## 5. Troubleshooting

| Gejala | Cek | Solusi |
|---|---|---|
| `docker/.env` tidak ditemukan | `Test-Path docker/.env` | copy dari `.env.example` |
| Postgres unhealthy | `docker compose logs postgres` | cek password/port; hapus volume jika korup |
| Superset 502/blank | `docker compose logs superset` | tunggu init; cek secret key |
| `psycopg2` error | `docker compose exec superset pip show psycopg2-binary` | rebuild image |
| Hop permission denied | `docker compose run ... hop ls -l /files` | perbaiki mount; lihat §6 |
| Hop tidak resolve env | `docker compose config` | pastikan env masuk service `hop` |
| `hop-run` exit 1 | log container | cek `${PROJECT_HOME}`, nama file, koneksi `postgres` |
| Chart error | Superset → dataset → refresh | `PUT /api/v1/dataset/<id>/refresh` |
| Port bentrok | `netstat -ano \| findstr :8088` | ubah `SUPERSET_PORT` di `.env` |

Log:

```powershell
docker compose -f docker/docker-compose.yml logs -f --tail 200 superset
docker compose -f docker/docker-compose.yml logs -f --tail 200 postgres
```

## 6. Permission mount (Windows)

Hop Web berjalan sebagai UID 501. Jika container tidak bisa menulis ke `hop/`:

```powershell
docker compose -f docker/docker-compose.yml run --rm --entrypoint sh hop -c "id; ls -ld /files; touch /files/.write-test && rm /files/.write-test"
```

Jika gagal:

1. Pastikan Docker Desktop memakai WSL2 backend.
2. Jalankan dari drive lokal (bukan network drive).
3. Fallback: pindahkan repo ke filesystem WSL2 (`\\wsl$\...`).

## 7. Reset

```powershell
# reset database saja (hapus semua data DWH)
docker compose -f docker/docker-compose.yml down
docker volume rm superstore-analytics_pgdata
docker compose -f docker/docker-compose.yml up -d --build

# reset penuh (termasuk Superset metadata)
docker compose -f docker/docker-compose.yml down -v
```

Setelah reset, jalankan setup §2 dan provisioning Superset.

## 8. Backup & restore

```powershell
# DWH
docker compose -f docker/docker-compose.yml exec -T postgres `
  pg_dump -U dwh -d superstore_dwh -Fc > backup_dwh.dump

# Superset metadata
docker compose -f docker/docker-compose.yml exec -T postgres `
  pg_dump -U superset -d superset_meta -Fc > backup_superset.dump

# Dashboard (ZIP)
docker compose -f docker/docker-compose.yml exec superset `
  superset export-dashboards -f /tmp/dashboards.zip
docker compose -f docker/docker-compose.yml cp superset:/tmp/dashboards.zip superset/assets/export/dashboards.zip
```

Restore:

```powershell
docker compose -f docker/docker-compose.yml exec -T postgres `
  pg_restore -U dwh -d superstore_dwh --clean --if-exists < backup_dwh.dump
```

## 9. Kredensial

| Kredensial | Lokasi |
|---|---|
| Postgres owner | `docker/.env` → `POSTGRES_*` |
| DWH role | `docker/.env` → `DWH_*` |
| Superset admin | `docker/.env` → `SUPERSET_ADMIN_*` |
| Superset secret | `docker/.env` → `SUPERSET_SECRET_KEY` |

Rotasi: ubah `.env` → `docker compose up -d` → perbarui koneksi Superset bila password
DWH berubah.

## 10. Upgrade

1. Ubah tag image di `docker/docker-compose.yml` (Pin!).
2. Baca release notes Hop/Superset.
3. `docker compose build --pull && docker compose up -d`.
4. Jalankan `verify.ps1` dan cek dashboard.
5. Ekspor ulang ZIP.

Jangan menaikkan versi di tengah eksekusi issue.
