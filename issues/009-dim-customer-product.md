# ISSUE-009 — `dim_customer` + `dim_product`

| Field | Value |
|---|---|
| Phase | 3 |
| Status | TODO |
| Depends on | 007 |
| Blocks | 011 |

## Context

Dua dimensi dengan aturan khusus: produk memiliki 32 ID dengan dua nama, dan
nama kanonik harus diambil dari order paling awal. Customer tidak memiliki
konflik segmen (0 kasus), tetapi tetap harus dideduplikasi.

## Scope

**In:** pipeline `dim_customer` (793) dan `dim_product` (1.862).
**Out:** dimensi lain, fact.

## Files

- `hop/pipelines/06_load_dim_customer.hpl` (baru)
- `hop/pipelines/07_load_dim_product.hpl` (baru)

## Implementation Notes

### Customer
- Sumber `stg.orders_raw`.
- Ambil `customer_id, customer_name, segment`.
- Deduplikasi per `customer_id`; urutkan `customer_id` sebelum output.
- Target 793 baris.

### Product
- Sumber `stg.orders_raw`.
- Ambil `product_id, product_name, category, sub_category, order_date`.
- Nama kanonik: baris dengan `order_date` paling awal per `product_id`
  (jika tanggal sama, urutkan `row_id` sebagai tie-breaker).
- `variant_count` = jumlah `product_name` unik per `product_id`.
- Target 1.862 baris.

- Gunakan `Sort Rows` + `Group by`/`Unique` native, bukan SQL window function.
- Identity key **tidak** dikirim dari stream; biarkan DB mengisi.
- Maksimum 10 transform per pipeline.

## Acceptance Criteria

- [ ] `dwh.dim_customer` = 793 baris, unik per `customer_id`.
- [ ] `dwh.dim_product` = 1.862 baris, unik per `product_id`.
- [ ] `dwh.dim_product.variant_count` total = 1.894 (1.862 + 32).
- [ ] Untuk `FUR-BO-10002213`, `product_name` = `DMI Eclipse Executive Suite Bookcases`.
- [ ] Tidak ada `NULL` pada natural key dan nama.
- [ ] Rerun setelah truncate menghasilkan count dan isi sama.

## Verification

```powershell
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "TRUNCATE dwh.dim_customer, dwh.dim_product RESTART IDENTITY CASCADE;"
.\scripts\hop-run.ps1 -File pipelines/06_load_dim_customer.hpl
.\scripts\hop-run.ps1 -File pipelines/07_load_dim_product.hpl
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT count(*) FROM dwh.dim_customer;
   SELECT count(*) FROM dwh.dim_product;
   SELECT sum(variant_count) FROM dwh.dim_product;
   SELECT product_name FROM dwh.dim_product WHERE product_id='FUR-BO-10002213';"
```

## Agent Prompt

> Kerjakan ISSUE-009. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Buat dua pipeline dimensi. Terapkan aturan nama kanonik produk (order_date paling
> awal, tie-breaker row_id) dan hitung `variant_count`. Deduplikasi customer. Gunakan
> transform native, identity key dari DB, dan layout STANDARDS. Verifikasi semua
> angka, termasuk contoh `FUR-BO-10002213`.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(etl): build customer and product dimensions`.
