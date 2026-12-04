# Superset 6.1.0 image resmi bersifat "lean" dan tidak membawa driver
# database apa pun. Tambahkan psycopg2 agar bisa terhubung ke PostgreSQL
# (metadata maupun DWH).
FROM apache/superset:6.1.0

USER root
# Image 6.1.0 menjalankan Superset dari virtualenv /app/.venv, bukan pip sistem.
RUN uv pip install --python /app/.venv/bin/python --no-cache "psycopg2-binary==2.9.13"
USER superset
