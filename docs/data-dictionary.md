# Data Dictionary — Superstore Analytics

## 1. Sumber: `Orders` (9.994 baris)

| Kolom sumber | Tipe | Target staging | Catatan |
|---|---|---|---|
| Row ID | int | `row_id` text | unik, jadi `order_line_id` |
| Order ID | text | `order_id` | 5.009 unik |
| Order Date | date | `order_date` text `yyyy-MM-dd` | 2014-01-03 s/d 2017-12-30 |
| Ship Date | date | `ship_date` | ≥ order_date |
| Ship Mode | text | `ship_mode` | 4 nilai |
| Customer ID | text | `customer_id` | 793 unik |
| Customer Name | text | `customer_name` | 1 nama per ID |
| Segment | text | `segment` | Consumer/Corporate/Home Office |
| Country | text | `country` | hanya United States |
| City | text | `city` | 531 |
| State | text | `state` | 49 |
| Postal Code | int | `postal_code` text | 631 nilai unik; 632 kombinasi geo; 449 baris 4 digit karena sumber integer (leading zero tidak tersedia) |
| Region | text | `region` | South/West/Central/East |
| Product ID | text | `product_id` | 1.862 unik, 32 punya 2 nama |
| Category | text | `category` | 3 nilai |
| Sub-Category | text | `sub_category` | 17 nilai |
| Product Name | text | `product_name` | perlu kanonikalisasi |
| Sales | float | `sales` text | ≥ 0 |
| Quantity | int | `quantity` text | 1–14 |
| Discount | float | `discount` text | 0–0.8 |
| Profit | float | `profit` text | bisa negatif |

## 2. Sumber: `Returns` (296 baris)

| Kolom | Target | Catatan |
|---|---|---|
| Returned | `returned` | selalu "Yes" |
| Order ID | `order_id` | semua ada di Orders |

## 3. Sumber: `People` (4 baris)

| Kolom | Target | Catatan |
|---|---|---|
| Person | `person` | nama manager |
| Region | `region` | 1 per region |

## 4. Staging

Semua kolom `text`, plus:

| Kolom | Tipe | Deskripsi |
|---|---|---|
| `_batch_id` | text | `YYYYMMDDTHHMMSSZ` |
| `_loaded_at` | timestamptz | default `now()` |

Tabel: `stg.orders_raw`, `stg.returns_raw`, `stg.people_raw`.

## 5. Dimensi

### `dwh.dim_date`
| Kolom | Tipe | Key |
|---|---|---|
| `date_key` | int | PK, `YYYYMMDD` |
| `full_date` | date | |
| `year`, `quarter`, `month`, `day` | int | |
| `month_name`, `day_name` | text | |
| `week_of_year` | int | |
| `is_weekend` | boolean | |

Rentang: **2014-01-01 s/d 2018-01-31** (1.492 baris). `ship_date` maksimum adalah
2018-01-05, jadi rentang harus melewati 2017.

### `dwh.dim_customer`
`customer_key` (identity PK), `customer_id` (unique), `customer_name`, `segment`.

### `dwh.dim_product`
`product_key` (identity PK), `product_id` (unique), `product_name` (kanonik),
`category`, `sub_category`, `variant_count` (jumlah nama unik).

### `dwh.dim_geo`
`geo_key` (identity PK), `city`, `state`, `postal_code`, `region`, `country`.
Unique: `(city, state, postal_code)`. Target **632 baris** (631 postal unik,
tetapi satu postal code dipakai oleh dua city/state berbeda).

### `dwh.dim_ship_mode`
`ship_mode_key` (identity PK), `ship_mode` (unique), `sla_days`.

| Ship Mode | SLA (hari) |
|---|---|
| Same Day | 0 |
| First Class | 2 |
| Second Class | 3 |
| Standard Class | 5 |

### `dwh.dim_region_manager`
`region_manager_key` (identity PK), `region` (unique), `person`.

## 6. Fact

### `dwh.fact_sales` (9.994 baris)
| Kolom | Tipe | Catatan |
|---|---|---|
| `order_line_id` | bigint | PK, dari Row ID |
| `order_id` | text | |
| `order_date_key` | int | FK dim_date |
| `ship_date_key` | int | FK dim_date |
| `customer_key` | bigint | FK |
| `product_key` | bigint | FK |
| `geo_key` | bigint | FK |
| `ship_mode_key` | bigint | FK |
| `quantity` | int | |
| `sales` | numeric(12,4) | |
| `discount` | numeric(5,4) | |
| `profit` | numeric(12,4) | |
| `unit_price` | numeric(12,4) | sales/quantity |
| `lead_time_days` | int | ship_date − order_date |
| `is_on_time` | boolean | ≤ sla |
| `_batch_id` | text | |
| `_loaded_at` | timestamptz | |

Index: `order_date_key`, `ship_mode_key`, `geo_key`, `product_key`, `customer_key`.

### `dwh.fact_returns` (296 baris)
`order_id` (PK), `order_date_key`, `_batch_id`, `_loaded_at`.

## 7. Reporting view

### `reporting.vw_ship_line`
Grain order line. Kolom: `order_line_id`, `order_id`, `order_date`, `order_date_key`,
`ship_date`, `ship_mode`, `sla_days`, `lead_time_days`, `is_on_time`, `region`, `state`,
`city`, `customer_key`, `product_key`, `sales`, `profit`.

### `reporting.vw_ship_mode_stats`
Grain ship mode. Kolom: `ship_mode`, `sla_days`, `total_orders`, `avg_lead_time`,
`p90_lead_time`, `on_time_orders`, `on_time_rate`.

### `reporting.vw_sales_line`
Grain order line. Kolom: `order_id`, `order_date`, `order_date_key`, `category`,
`sub_category`, `segment`, `region`, `ship_mode`, `sales`, `profit`, `discount`,
`quantity`, `margin_pct`.

### `reporting.vw_return_rate`
Grain category. Kolom: `category`, `total_orders`, `returned_orders`, `return_rate`.

## 8. Metrik Superset

| Nama metrik | Definisi |
|---|---|
| `total_orders` | `COUNT(DISTINCT order_id)` |
| `total_lines` | `COUNT(*)` |
| `avg_lead_time` | `AVG(lead_time_days)` |
| `on_time_rate` | `SUM(CASE WHEN is_on_time THEN 1 ELSE 0 END)::float / COUNT(*)` |
| `revenue` | `SUM(sales)` |
| `profit` | `SUM(profit)` |
| `margin_pct` | `SUM(profit) / NULLIF(SUM(sales),0)` |
| `aov` | `SUM(sales) / COUNT(DISTINCT order_id)` |
| `return_rate` | `SUM(returned_orders)::float / SUM(total_orders)` |

## 9. Aturan kualitas data

| ID | Aturan | Aksi jika gagal |
|---|---|---|
| DQ-01 | `orders_raw` = 9.994 | stop |
| DQ-02 | `returns_raw` = 296 | stop |
| DQ-03 | `people_raw` = 4 | stop |
| DQ-04 | `fact_sales` = 9.994 | stop |
| DQ-05 | `dim_customer` = 793 | stop |
| DQ-06 | `dim_product` = 1.862 | stop |
| DQ-07 | `dim_geo` = 632 | stop |
| DQ-08 | `fact_returns` = 296 | stop |
| DQ-09 | total sales staging = fact | stop |
| DQ-10 | total profit staging = fact | stop |
| DQ-11 | tidak ada FK NULL | stop |
| DQ-12 | tidak ada duplikat natural key | stop |
| DQ-13 | `lead_time_days` 0–7 | warning |
| DQ-14 | `quantity` 1–14 | warning |
| DQ-15 | `discount` 0–0.8 | warning |
| DQ-16 | `sales >= 0` | stop |

## 10. Pemetaan aturan khusus

| Kasus | Aturan |
|---|---|
| 32 Product ID dengan 2 nama | nama kanonik = nama pada `order_date` paling awal |
| 11 (city,state) dengan postal ganda | key geo = `(city,state,postal_code)` |
| Customer dengan >1 segmen | segmen pada order terakhir |
| Return tanpa tanggal | ambil `order_date` dari `Orders` |
| Postal Code 4 digit (449 baris) | simpan text apa adanya; leading zero tidak dapat direkonstruksi |
| Ship Date < Order Date | tolak (DQ-13) |
