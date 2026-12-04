# ISSUE-002 — Docker Compose core

| Field | Value |
|---|---|
| Phase | 0 |
| Status | TODO |
| Depends on | 001 |
| Blocks | 003 |

## Context

`docker/docker-compose.yml` sudah berisi Postgres 17.12, Redis 7, Superset 6.1.0
(derived image + psycopg2), `superset-init`, serta profil `etl`/`gui`. Belum pernah
di-build dan dijalankan. Tujuan issue ini membuktikan stack benar-benar hidup.

## Scope

**In:** build image, start core stack, verifikasi healthcheck, database, driver.
**Out:** ETL, pembuatan aset Superset.

## Files

- `docker/.env` (dibuat dari `.env.example`, tidak di-commit)
- `docker/docker-compose.yml` (perbaikan bila perlu)
- `docker/superset/Dockerfile` (perbaikan bila perlu)

## Steps

1. `Copy-Item docker/.env.example docker/.env`, isi semua `CHANGE_ME`.
2. `docker compose -f docker/docker-compose.yml config` — pastikan valid.
3. `docker compose -f docker/docker-compose.yml up -d --build`.
4. Tunggu healthcheck; cek log `superset-init`.
5. Verifikasi database `superstore_dwh` dan role `dwh` ada.
6. Verifikasi `psycopg2` tersedia di container Superset.

Jika port 5432/8088/8080 bentrok, ubah variabel di `.env` — jangan mengubah compose
tanpa mencatat alasan.

## Acceptance Criteria

- [ ] `docker compose ps` menunjukkan `postgres` healthy dan `superset` healthy.
- [ ] `redis` berjalan.
- [ ] `superset-init` exit 0.
- [ ] Database `superstore_dwh` ada dan dimiliki role `dwh`.
- [ ] `http://localhost:8088/health` mengembalikan 200.
- [ ] `python -c "import psycopg2"` sukses di container Superset.
- [ ] Login admin berhasil via `POST /api/v1/security/login`.

## Verification

```powershell
docker compose -f docker/docker-compose.yml ps
docker compose -f docker/docker-compose.yml exec -T postgres `
  psql -U superset -d superset_meta -c "SELECT datname FROM pg_database WHERE datname='superstore_dwh';"
docker compose -f docker/docker-compose.yml exec -T superset python -c "import psycopg2; print(psycopg2.__version__)"
(Invoke-WebRequest http://localhost:8088/health -UseBasicParsing).StatusCode
docker compose -f docker/docker-compose.yml logs --tail 50 superset-init
```

## Agent Prompt

> Kerjakan ISSUE-002. Salin `docker/.env.example` ke `docker/.env` dan isi nilainya
> (gunakan password sederhana tanpa karakter khusus). Build dan jalankan core stack,
> lalu verifikasi healthcheck, database `superstore_dwh`, role `dwh`, dan psycopg2.
> Perbaiki compose/Dockerfile hanya jika ada error nyata, dan catat alasannya di commit.
> Jangan menjalankan `down -v`.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `chore(docker): verify core stack`.
