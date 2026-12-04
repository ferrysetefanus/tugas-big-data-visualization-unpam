# AGENTS.md — Aturan Wajib Agent

Dokumen ini adalah kontrak kerja untuk semua agent AI (OpenCode, DeepSeek, Claude Code, Codex)
yang mengeksekusi proyek ini. Aturan di sini **mengikat** dan mengalahkan preferensi default agent.

Dokumen pendukung:
- Rencana eksekusi: `docs/development-plan.md`
- Arsitektur & keputusan desain: `docs/architecture.md`
- Skema & metrik: `docs/data-dictionary.md`
- Prosedur operasional: `docs/runbook.md`
- Backlog: `issues/README.md`
- Skill proyek: `.agents/skills/superstore-analytics/SKILL.md`

---

## 1. Urutan baca sebelum bekerja

1. `AGENTS.md` (file ini)
2. `issues/README.md` → pilih issue
3. File issue yang akan dikerjakan
4. `docs/architecture.md` dan `docs/data-dictionary.md`
5. `.agents/skills/superstore-analytics/SKILL.md`
6. Untuk file `.hpl`/`.hwf`: **wajib** buka skill `apache-hop-development` dan `STANDARDS.md`

---

## 2. Misi & batas lingkup

Bangun pipeline ETL Apache Hop dari `data/sample_-_superstore.xlsx` ke PostgreSQL,
lalu dashboard Superset dengan fokus **shipping operations** plus satu halaman
**Sales & Profit Context**.

**In scope:** 3 sheet sumber, star schema, 4 reporting view, 21 chart, 2 dashboard.
**Out of scope:** data eksternal, SCD Type 2, streaming, machine learning, map/geo chart,
synthetic data (kecuali ISSUE-019), deployment cloud.

---

## 3. Aturan keras (tidak boleh dilanggar)

1. **Jangan pernah mengubah `data/sample_-_superstore.xlsx`.** File sumber read-only.
2. **Jangan commit `docker/.env`** atau menulis secret ke file yang di-track git.
3. **Jangan menjalankan `docker compose down -v`, `docker volume rm`, atau `TRUNCATE`/`DROP`
   di luar workflow ETL** tanpa persetujuan manusia.
4. **Jangan menebak struktur XML Hop.** Verifikasi `<type>` dan struktur transform dari
   skill `apache-hop-development` (`TRANSFORMS_*.md` atau test case `.hpl`).
5. **Jangan memakai GUI sebagai jalur implementasi.** Pipeline/workflow ditulis sebagai XML
   oleh agent dan dieksekusi via `hop-run`. GUI hanya untuk inspeksi.
6. **Jangan menambah dependensi baru** (library Python, image, tool) tanpa mencatat alasan
   di issue dan memperbarui `docs/architecture.md`.
7. **Jangan mengubah acceptance criteria issue** agar terlihat lulus. Jika tidak tercapai,
   tandai issue `BLOCKED` dan jelaskan.
8. **Satu issue = satu sesi kerja.** Jangan mengerjakan issue lain di tengah jalan.
9. **Jangan menulis SQL `SELECT *`** di view/reporting yang dipakai Superset.
10. **Jangan hardcode host, port, password, atau path** di pipeline, SQL, atau script.
    Gunakan `${PROJECT_HOME}`, `${DATA_HOME}`, dan environment variable.

---

## 4. Skill yang wajib dimuat

| Pekerjaan | Skill |
|---|---|
| Semua issue | `superstore-analytics` (proyek ini) |
| Membuat/mengubah `.hpl` atau `.hwf` | `apache-hop-development` **wajib** |
| Provisioning Superset | `superstore-analytics` → `references/superset-provisioning.md` |

Jika skill `apache-hop-development` tidak tersedia, **berhenti** dan laporkan. Jangan menulis
XML Hop dari ingatan.

---

## 5. Stack & versi (jangan diubah tanpa keputusan manusia)

| Komponen | Versi | Catatan |
|---|---|---|
| Apache Hop | `2.20.0` | Java 21 di dalam image |
| Apache Hop Web | `2.20.0` | opsional, profil `gui` |
| PostgreSQL | `17.12` | dua database: `superset_meta`, `superstore_dwh` |
| Superset | `6.1.0` | derived image + `psycopg2-binary==2.9.13` |
| Redis | `7` | cache Superset |
| PowerShell | 5.1+ | script di `scripts/` |

---

## 6. Peta repo

```
docker/          compose, .env.example, image Superset, init Postgres
hop/             project-config.json, metadata/, pipelines/, workflows/
sql/             DDL (ddl/), view (views/), seed (seed/)
superset/        script bootstrap & aset dashboard
scripts/         hop-run.ps1, verify.ps1
docs/            plan, architecture, data dictionary, runbook
issues/          backlog 001–019
data/            sumber Excel (read-only)
```

---

## 7. Perintah standar

```powershell
# Start core stack
docker compose -f docker/docker-compose.yml up -d --build

# Status
docker compose -f docker/docker-compose.yml ps

# Jalankan pipeline/workflow
.\scripts\hop-run.ps1 -File pipelines/00_smoke_test.hpl
.\scripts\hop-run.ps1 -File workflows/main.hwf

# Verifikasi
.\scripts\verify.ps1
.\scripts\verify.ps1 -SkipEtl

# psql interaktif
docker compose -f docker/docker-compose.yml exec postgres psql -U dwh -d superstore_dwh

# Superset GUI
# http://localhost:8088

# Hop Web (opsional)
docker compose -f docker/docker-compose.yml --profile gui up -d hop-web
```

Semua perintah dijalankan dari **root repo**.

---

## 8. Protokol eksekusi issue

Untuk setiap issue:

1. **Baca** issue + dependencies. Jika dependency belum `DONE`, tandai `BLOCKED`, jangan lanjut.
2. **Rencanakan** 3–7 langkah. Tulis rencana di komentar kerja (bukan di file issue).
3. **Implementasi** hanya file yang tercantum di bagian `Files`.
4. **Verifikasi** dengan perintah di bagian `Verification`. Semua harus exit code 0.
5. **Perbarui** `issues/README.md`: status `TODO → IN_PROGRESS → DONE` (atau `BLOCKED`).
6. **Commit** dengan format di bawah.

Status yang diizinkan: `TODO`, `IN_PROGRESS`, `BLOCKED`, `DONE`, `BACKLOG`.

Jika verifikasi gagal: perbaiki maksimal 3 kali. Setelah itu `BLOCKED` + tulis hipotesis
penyebab dan langkah reproduksi.

---

## 9. Aturan Hop XML

Ringkasan wajib (detail di skill `apache-hop-development`):

- Header `<?xml version="1.0" encoding="UTF-8"?>`.
- `<name_sync_with_filename>Y</name_sync_with_filename>`.
- `<notepads>` wajib berisi `#Story`, `#HowToTest`, `#Author` (dengan atribusi AI),
  font `Noto Sans` 10, posisi `yloc=0`, baris ≤ 40 karakter.
- Maksimum **20 transform** per pipeline, **15 action** per workflow.
- Nama transform/action ≤ **20 karakter**, tanpa prefix tipe, tanpa ekstensi file.
- Layout grid **32px**; jarak horizontal ≥ 192px, vertikal 128/160px; pola S/U-curve.
- Gunakan `${PROJECT_HOME}` / `${DATA_HOME}`; jangan path absolut.
- Native transform diutamakan; hindari JavaScript.
- Sebelum output: `Select Values` untuk membersihkan stream.
- Routing (`FilterRows`, `SwitchCase`) wajib punya target eksplisit.
- Logging cabang ganda wajib `distribute` eksplisit.
- Setiap pipeline harus idempotent (aman dijalankan ulang).
- Nama file: `NN_subject.hpl` / `NN_subject.hwf` (contoh `02_load_stg_orders.hpl`).

Koneksi database: nama **`postgres`**, metadata di `hop/metadata/rdbms/postgres.json`.
Jangan membuat koneksi baru dengan nama lain.

---

## 10. Aturan SQL & database

- Skema: `stg` (mentah), `dwh` (dimensi/fact), `reporting` (view).
- Penamaan: `snake_case`, tabel plural (`orders_raw`, `dim_customer`), kolom deskriptif.
- Staging **semua kolom `text`** + `_batch_id text`, `_loaded_at timestamptz`.
- DWH: tipe eksplisit, `NOT NULL` pada key, FK pada fact, index pada kolom filter Superset.
- Surrogate key dimensi: `GENERATED BY DEFAULT AS IDENTITY`; reset via
  `TRUNCATE ... RESTART IDENTITY CASCADE` (hanya di workflow ETL).
- Load bersifat **full refresh**; setiap pipeline didahului truncate tabel target.
- `_batch_id` format: `YYYYMMDDTHHMMSSZ` (UTC).
- Tanggal: `date_key` = `YYYYMMDD` (integer), `ship_date_key` merujuk `dim_date`.
- Jangan menyimpan password di SQL. Koneksi memakai role `dwh`.

---

## 11. Aturan Superset

- Semua provisioning lewat **REST API** dari script Python di `superset/`.
- Versi di-pin; jangan memakai `latest` atau `-dev`.
- Login: `POST /api/v1/security/login` → bearer token.
- Urutan: database → dataset → chart → dashboard.
- Nama aset deterministik dan berbahasa Inggris untuk identifier, judul chart berbahasa Indonesia.
- Script harus **idempotent**: cek dulu, baru create; update bila sudah ada.
- Setelah provisioning, ekspor ZIP ke `superset/assets/export/` sebagai backup.
- Jangan mengubah dashboard manual tanpa mengekspor ulang ZIP.

---

## 12. Kontrak data (angka acuan)

| Metrik | Nilai |
|---|---|
| Baris `Orders` | 9.994 |
| Order unik | 5.009 |
| Customer unik | 793 |
| Produk unik | 1.862 |
| Baris `Returns` | 296 |
| Baris `People` | 4 |
| `dim_geo` | 632 |
| Rentang tanggal | 2014-01-03 s/d 2017-12-30 |

Aturan:
- Produk dengan 2 nama (32 ID): nama kanonik = nama pada `order_date` paling awal.
- Geo key = kombinasi `(city, state, postal_code)`.
- SLA: Same Day 0, First Class 2, Second Class 3, Standard 5 hari.
- `lead_time_days = ship_date - order_date`.
- `is_on_time = lead_time_days <= sla_days`.

Jika hasil berbeda dari angka acuan, **jangan lanjut** — selidiki dan laporkan.

---

## 13. Definition of Done

Sebuah issue `DONE` hanya jika:

- [ ] Semua acceptance criteria tercentang.
- [ ] Semua perintah verifikasi lulus (exit code 0).
- [ ] Tidak ada secret/path absolut yang di-commit.
- [ ] `issues/README.md` diperbarui.
- [ ] Untuk `.hpl`/`.hwf`: lolos checklist STANDARDS (notepad, layout, limit, penamaan).
- [ ] Perubahan di-commit dengan pesan yang benar.

---

## 14. Git & commit

Format: `<type>(<scope>): <ringkasan>` — contoh:

```
feat(etl): add staging load for orders sheet
fix(superset): handle existing database on bootstrap
docs(issues): mark 007 done
```

`type`: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`.
Satu commit per issue (boleh beberapa commit kecil, squash saat selesai).
Jangan commit file `.env`, log, atau ZIP besar tanpa alasan.

---

## 15. Saat terblokir

Tulis di issue:

```md
## Blocker
- Gejala:
- Perintah yang gagal:
- Output/error:
- Hipotesis:
- Yang sudah dicoba:
- Bantuan yang dibutuhkan:
```

Lalu set status `BLOCKED`. Jangan mengubah arsitektur atau menurunkan acceptance criteria
sendiri untuk "menyelesaikan" issue.

---

## 16. Larangan khusus agent

- Jangan mengarang angka atau hasil verifikasi.
- Jangan menandai `DONE` tanpa menjalankan verifikasi.
- Jangan menghapus file yang tidak terkait issue.
- Jangan menulis ulang `AGENTS.md`, `docs/development-plan.md`, atau `issues/*` kecuali
  issue memang meminta (mis. ISSUE-018).
- Jangan memakai `git push`, `docker push`, atau mengubah remote tanpa izin.
