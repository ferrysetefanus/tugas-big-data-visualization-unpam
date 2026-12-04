# Data Model Reference

## 1. Sumber

`data/sample_-_superstore.xlsx`

| Sheet | Baris | Grain | Catatan |
|---|---|---|---|
| `Orders` | 9.994 | order line | 21 kolom, tanpa null/duplikat |
| `Returns` | 296 | order | hanya `Returned`, `Order ID`; tanpa tanggal |
| `People` | 4 | region | satu manager per region |

Rentang: 2014-01-03 s/d 2017-12-30. Negara: hanya United States.

## 2. Star schema

```
                 dim_date
                    │
dim_customer ── fact_sales ── dim_product
                    │
dim_geo ────────┘   │   └──── dim_ship_mode
                    │
             dim_region_manager

fact_returns (order grain) ── dim_date (via order_date)
```

### Grain

- `fact_sales`: satu baris per order line (`order_line_id` = `Row ID` sumber).
- `fact_returns`: satu baris per order yang diretur.

### Surrogate key

| Tabel | PK | Natural key |
|---|---|---|
| `dim_date` | `date_key` (YYYYMMDD) | tanggal |
| `dim_customer` | `customer_key` identity | `customer_id` |
| `dim_product` | `product_key` identity | `product_id` |
| `dim_geo` | `geo_key` identity | `(city, state, postal_code)` |
| `dim_ship_mode` | `ship_mode_key` identity | `ship_mode` |
| `dim_region_manager` | `region_manager_key` identity | `region` |

Full refresh: `TRUNCATE ... RESTART IDENTITY CASCADE` mengosongkan dimensi dan fact.
Urutan truncate: fact dulu, lalu dimensi.

## 3. Kolom penting

### `stg.orders_raw`
Semua `text`, ditambah `_batch_id`, `_loaded_at`.
Kolom: `row_id, order_id, order_date, ship_date, ship_mode, customer_id, customer_name,
segment, country, city, state, postal_code, region, product_id, category, sub_category,
product_name, sales, quantity, discount, profit`.

### `dwh.fact_sales`
`order_line_id` (PK), `order_id`, `order_date_key`, `ship_date_key`, `customer_key`,
`product_key`, `geo_key`, `ship_mode_key`, `quantity int`, `sales numeric(12,4)`,
`discount numeric(5,4)`, `profit numeric(12,4)`, `unit_price numeric(12,4)`,
`lead_time_days int`, `is_on_time boolean`, `_batch_id`, `_loaded_at`.

### `dwh.fact_returns`
`order_id` (PK), `order_date_key`, `_batch_id`, `_loaded_at`.

### `dwh.dim_ship_mode`
`ship_mode_key`, `ship_mode`, `sla_days int`.
SLA: Same Day 0, First Class 2, Second Class 3, Standard 5.

## 4. Aturan kualitas data

| Aturan | Implementasi |
|---|---|
| Produk 2 nama (32 ID) | nama kanonik dari `order_date` paling awal; simpan `variant_count` |
| City-state postal ganda (11 pasangan) | geo key gabungan `(city,state,postal_code)` |
| Customer dengan >1 segmen | ambil segmen pada order terakhir; catat di DQ |
| Return tanpa tanggal | gunakan `order_date` dari `Orders` |
| Semua kolom staging text | cast eksplisit di pipeline dimensi/fact |
| Sales = 0 | tidak ada di sumber; tetap tolak di DQ |

## 5. Metrik & formula

| Metrik | Formula |
|---|---|
| `lead_time_days` | `ship_date - order_date` (hari) |
| `is_on_time` | `lead_time_days <= sla_days` |
| `on_time_rate` | `sum(is_on_time::int) / count(*)` |
| `avg_lead_time` | `avg(lead_time_days)` |
| `p90_lead_time` | `percentile_cont(0.9) within group (order by lead_time_days)` |
| `revenue` | `sum(sales)` |
| `profit` | `sum(profit)` |
| `margin_pct` | `sum(profit) / nullif(sum(sales),0)` |
| `aov` | `sum(sales) / count(distinct order_id)` |
| `return_rate` | `count(distinct returned order_id) / count(distinct order_id)` |

## 6. Reporting view

| View | Grain | Dipakai untuk |
|---|---|---|
| `reporting.vw_ship_line` | order line | histogram, filter, tabel state |
| `reporting.vw_ship_mode_stats` | ship mode | bar avg + P90 per mode |
| `reporting.vw_sales_line` | order line | tren, profit, scatter, top produk |
| `reporting.vw_return_rate` | category | return rate per category |

## 7. Angka acuan verifikasi

```
orders_raw       9994
orders unik      5009
customer         793
produk           1862
returns          296
people           4
dim_geo          632
fact_sales       9994
fact_returns     296
```
