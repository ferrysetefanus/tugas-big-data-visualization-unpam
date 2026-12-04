#!/bin/sh
# Dijalankan sekali saat volume Postgres pertama kali dibuat.
set -eu

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  -c "CREATE ROLE ${DWH_USER} LOGIN PASSWORD '${DWH_PASSWORD}';"

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  -c "CREATE DATABASE ${DWH_DB} OWNER ${DWH_USER};"

# Schema dibuat sebagai role DWH agar tabel di dalamnya dimiliki user yang benar.
# Saat init, server sementara hanya listen di Unix socket (bukan 127.0.0.1),
# jadi koneksi harus lewat socket lokal.
PGPASSWORD="${DWH_PASSWORD}" psql \
  --username "$DWH_USER" \
  --dbname "$DWH_DB" \
  -v ON_ERROR_STOP=1 \
  -c "CREATE SCHEMA IF NOT EXISTS stg; CREATE SCHEMA IF NOT EXISTS dwh; CREATE SCHEMA IF NOT EXISTS reporting;"
