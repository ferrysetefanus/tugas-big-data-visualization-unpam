# Superset 6.1.0 image resmi bersifat "lean" dan tidak membawa driver
# database apa pun. Tambahkan psycopg2 agar bisa terhubung ke PostgreSQL
# (metadata maupun DWH).
FROM apache/superset:6.1.0

USER root
RUN pip install --no-cache-dir "psycopg2-binary==2.9.13"
USER superset
