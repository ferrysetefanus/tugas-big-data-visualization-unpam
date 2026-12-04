# Profiling Report — Superstore Source

> Dokumen ini dihasilkan otomatis oleh `python scripts/profile_source.py`.
> File sumber bersifat read-only dan tidak diubah oleh script.

## 1. Sumber

| Item | Nilai |
|---|---|
| File | `data/sample_-_superstore.xlsx` |
| Ukuran | 1.337.506 byte |
| SHA-256 | `b8ea79868d97d29c87385436d171d37d49e8816717a9f6f74d61876211558cff` |
| Sheet | `Orders`, `Returns`, `People` |
| Status kontrak | **LULUS** |

## 2. Angka acuan

| Metrik | Hasil | Acuan | Status |
|---|---:|---:|---|
| Baris Orders | 9.994 | 9.994 | LULUS |
| Order ID unik | 5.009 | 5.009 | LULUS |
| Customer ID unik | 793 | 793 | LULUS |
| Product ID unik | 1.862 | 1.862 | LULUS |
| Baris Returns | 296 | 296 | LULUS |
| Baris People | 4 | 4 | LULUS |
| Kombinasi geo unik | 632 | 632 | LULUS |
| Product ID dengan >1 nama | 32 | 32 | LULUS |
| City-state dengan postal ganda | 11 | 11 | LULUS |
| order_date minimum | 2014-01-03 | 2014-01-03 | LULUS |
| order_date maksimum | 2017-12-30 | 2017-12-30 | LULUS |
| ship_date maksimum | 2018-01-05 | 2018-01-05 | LULUS |

## 3. Profil Orders

| Metrik | Nilai |
|---|---:|
| Baris | 9.994 |
| Kolom | 21 |
| Sel null | 0 |
| Baris duplikat | 0 |
| Row ID duplikat | 0 |
| Order ID unik | 5.009 |
| Customer ID unik | 793 |
| Customer Name unik | 793 |
| Product ID unik | 1.862 |
| Product Name unik | 1.850 |
| City unik | 531 |
| State unik | 49 |
| Postal Code unik | 631 |
| Kombinasi geo unik (city, state, postal) | 632 |
| Negara | United States |
| `order_date` | 2014-01-03 s/d 2017-12-30 |
| `ship_date` | 2014-01-07 s/d 2018-01-05 |
| `lead_time_days` min / max / mean / p90 | 0 / 7 / 3,9582 / 6,0 |
| Baris `ship_date < order_date` | 0 |
| Customer dengan >1 nama | 0 |
| Customer dengan >1 segmen | 0 |
| Total Sales | 2.297.200,8603 |
| Total Profit | 286.397,0217 |
| Quantity min / max | 1 / 14 |
| Discount min / max | 0,0 / 0,8 |

Distribusi panjang `Postal Code`: 4 digit = 449 baris, 5 digit = 9.545 baris. Kolom sumber bertipe integer sehingga leading zero tidak tersedia; nilai disimpan apa adanya sebagai text di staging.

## 4. Distribusi

### Ship Mode

| Nilai | Baris | Persentase |
|---|---:|---:|
| Standard Class | 5.968 | 59,7% |
| Second Class | 1.945 | 19,5% |
| First Class | 1.538 | 15,4% |
| Same Day | 543 | 5,4% |

### Segment

| Nilai | Baris | Persentase |
|---|---:|---:|
| Consumer | 5.191 | 51,9% |
| Corporate | 3.020 | 30,2% |
| Home Office | 1.783 | 17,8% |

### Region

| Nilai | Baris | Persentase |
|---|---:|---:|
| West | 3.203 | 32,0% |
| East | 2.848 | 28,5% |
| Central | 2.323 | 23,2% |
| South | 1.620 | 16,2% |

### Category

| Nilai | Baris | Persentase |
|---|---:|---:|
| Office Supplies | 6.026 | 60,3% |
| Furniture | 2.121 | 21,2% |
| Technology | 1.847 | 18,5% |

### Sub-Category

| Nilai | Baris | Persentase |
|---|---:|---:|
| Binders | 1.523 | 15,2% |
| Paper | 1.370 | 13,7% |
| Furnishings | 957 | 9,6% |
| Phones | 889 | 8,9% |
| Storage | 846 | 8,5% |
| Art | 796 | 8,0% |
| Accessories | 775 | 7,8% |
| Chairs | 617 | 6,2% |
| Appliances | 466 | 4,7% |
| Labels | 364 | 3,6% |
| Tables | 319 | 3,2% |
| Envelopes | 254 | 2,5% |
| Bookcases | 228 | 2,3% |
| Fasteners | 217 | 2,2% |
| Supplies | 190 | 1,9% |
| Machines | 115 | 1,2% |
| Copiers | 68 | 0,7% |

## 5. Temuan kualitas data

### 5.1 Product ID dengan lebih dari satu nama

Ditemukan **32 Product ID** dengan lebih dari satu nama. Nama kanonik ditentukan dari `Order Date` paling awal; `Row ID` dipakai sebagai tie-breaker.

| Product ID | Jumlah nama | Nama kanonik | Nama lain |
|---|---:|---|---|
| FUR-BO-10002213 | 2 | DMI Eclipse Executive Suite Bookcases | Sauder Forest Hills Library, Woodland Oak Finish |
| FUR-CH-10001146 | 2 | Global Value Mid-Back Manager's Chair, Gray | Global Task Chair, Black |
| FUR-FU-10001473 | 2 | DAX Wood Document Frame | Eldon Executive Woodline II Desk Accessories, Mahogany |
| FUR-FU-10004017 | 2 | Executive Impressions 13" Chairman Wall Clock | Tenex Contemporary Contur Chairmats for Low and Medium Pile Carpet, Computer, 39" x 49" |
| FUR-FU-10004091 | 2 | Howard Miller 13" Diameter Goldtone Round Wall Clock | Eldon 200 Class Desk Accessories, Black |
| FUR-FU-10004270 | 2 | Executive Impressions 13" Clairmont Wall Clock | Eldon Image Series Desk Accessories, Burgundy |
| FUR-FU-10004848 | 2 | Howard Miller 13-3/4" Diameter Brushed Chrome Round Wall Clock | DAX Solid Wood Frames |
| FUR-FU-10004864 | 2 | Howard Miller 14-1/2" Diameter Chrome Round Wall Clock | Eldon 500 Class Desk Accessories |
| OFF-AP-10000576 | 2 | Belkin 7 Outlet SurgeMaster II | Belkin 325VA UPS Surge Protector, 6' |
| OFF-AR-10001149 | 2 | Avery Hi-Liter Comfort Grip Fluorescent Highlighter, Yellow Ink | Sanford Colorific Colored Pencils, 12/Box |
| OFF-BI-10002026 | 2 | Avery Arch Ring Binders | Ibico Recycled Linen-Style Covers |
| OFF-BI-10004632 | 2 | Ibico Hi-Tech Manual Binding System | GBC Binding covers |
| OFF-BI-10004654 | 2 | VariCap6 Expandable Binder | Avery Binding System Hidden Tab Executive Style Index Sets |
| OFF-PA-10000357 | 2 | Xerox 1888 | White Dual Perf Computer Printout Paper, 2700 Sheets, 1 Part, Heavyweight, 20 lbs., 14 7/8 x 11 |
| OFF-PA-10000477 | 2 | Xerox 1952 | Xerox 22 |
| OFF-PA-10000659 | 2 | TOPS Carbonless Receipt Book, Four 2-3/4 x 7-1/4 Money Receipts per Page | Adams Phone Message Book, Professional, 400 Message Capacity, 5 3/6” x 11” |
| OFF-PA-10001166 | 2 | Xerox 2 | Xerox 1932 |
| OFF-PA-10001970 | 2 | Xerox 1881 | Xerox 1908 |
| OFF-PA-10002195 | 2 | Xerox 1966 | RSVP Cards & Envelopes, Blank White, 8-1/2" X 11", 24 Cards/25 Envelopes/Set |
| OFF-PA-10002377 | 2 | Xerox 1916 | Adams Telephone Message Book W/Dividers/Space For Phone Numbers, 5 1/4"X8 1/2", 200/Messages |
| OFF-PA-10003022 | 2 | Xerox 1992 | Standard Line “While You Were Out” Hardbound Telephone Message Book |
| OFF-ST-10001228 | 2 | Fellowes Personal Hanging Folder Files, Navy | Personal File Boxes with Fold-Down Carry Handle |
| OFF-ST-10004950 | 2 | Acco Perma 3000 Stacking Storage Drawers | Tenex Personal Filing Tote With Secure Closure Lid, Black/Frost |
| TEC-AC-10002049 | 2 | Plantronics Savi W720 Multi-Device Wireless Headset System | Logitech G19 Programmable Gaming Keyboard |
| TEC-AC-10002550 | 2 | Maxell 4.7GB DVD-RW 3/Pack | Memorex 25GB 6X Branded Blu-Ray Recordable Disc, 30/Pack |
| TEC-AC-10003832 | 2 | Imation 16GB Mini TravelDrive USB 2.0 Flash Drive | Logitech P710e Mobile Speakerphone |
| TEC-MA-10001148 | 2 | Swingline SM12-08 MicroCut Jam Free Shredder | Okidata MB491 Multifunction Printer |
| TEC-PH-10001530 | 2 | Plantronics Voyager Pro Legend | Cisco Unified IP Phone 7945G VoIP phone |
| TEC-PH-10001795 | 2 | ClearOne CHATAttach 160 - speaker phone | RCA H5401RE1 DECT 6.0 4-Line Cordless Handset With Caller ID/Call Waiting |
| TEC-PH-10002200 | 2 | Aastra 6757i CT Wireless VoIP phone | Samsung Galaxy Note 2 |
| TEC-PH-10002310 | 2 | Panasonic KX T7731-B Digital phone | Plantronics Calisto P620-M USB Wireless Speakerphone System |
| TEC-PH-10004531 | 2 | AT&T CL2909 | OtterBox Commuter Series Case - iPhone 5 & 5s |

### 5.2 City-state dengan postal ganda

Ditemukan **11 pasangan (City, State)** dengan lebih dari satu Postal Code. Geo key memakai kombinasi `(city, state, postal_code)` sehingga menghasilkan 632 kombinasi unik.

| City | State | Jumlah postal | Postal Code | Baris |
|---|---|---:|---|---:|
| Chicago | Illinois | 3 | 60610, 60623, 60653 | 314 |
| Dallas | Texas | 3 | 75081, 75217, 75220 | 157 |
| Detroit | Michigan | 3 | 48205, 48227, 48234 | 115 |
| Houston | Texas | 4 | 77036, 77041, 77070, 77095 | 377 |
| Los Angeles | California | 6 | 90004, 90008, 90032, 90036, 90045, 90049 | 747 |
| Miami | Florida | 3 | 33142, 33178, 33180 | 57 |
| New York City | New York | 4 | 10009, 10011, 10024, 10035 | 915 |
| Philadelphia | Pennsylvania | 4 | 19120, 19134, 19140, 19143 | 537 |
| San Diego | California | 3 | 92024, 92037, 92105 | 170 |
| San Francisco | California | 3 | 94109, 94110, 94122 | 510 |
| Seattle | Washington | 3 | 98103, 98105, 98115 | 428 |

### 5.3 Returns

| Metrik | Nilai |
|---|---:|
| Baris | 296 |
| Kolom | 2 |
| Sel null | 0 |
| Baris duplikat | 0 |
| Order ID unik | 296 |
| Order ID duplikat | 0 |
| Order ID ditemukan di Orders | 296 |
| Order ID tidak ditemukan di Orders | 0 |

Nilai `Returned`: `Yes` = 296. Sheet `Returns` tidak memiliki kolom tanggal; `order_date` untuk `fact_returns` harus diambil dari `Orders`.

### 5.4 People

| Person | Region |
|---|---|
| Kelly Williams | Central |
| Chuck Magee | East |
| Cassandra Brandow | South |
| Anna Andreadi | West |

Jumlah baris: 4; region unik: 4; satu manager per region: ya; region cocok dengan Orders: ya.

### 5.5 Catatan kualitas lain

- Sel null: Orders 0, Returns 0, People 0; baris duplikat: Orders 0, Returns 0, People 0.
- Baris dengan `ship_date < order_date`: 0.
- Customer dengan lebih dari satu nama: 0; lebih dari satu segmen: 0.
- Negara: United States.
- Sebanyak 449 baris memiliki Postal Code 4 digit karena sumber menyimpannya sebagai integer; leading zero tidak dapat direkonstruksi.

## 6. Implikasi untuk DDL/ETL

- `dim_geo`: target 632 baris, natural key `(city, state, postal_code)`.
- `dim_product`: target 1.862 baris; nama kanonik dari `order_date` paling awal; simpan `variant_count`.
- `dim_customer`: target 793 baris.
- `dim_date`: harus mencakup 2014-01-01 s/d 2018-01-31 karena `ship_date` maksimum 2018-01-05.
- `fact_sales`: target 9.994 baris; `fact_returns`: target 296 baris.
- Staging menyimpan semua kolom sebagai text; Postal Code 4 digit dipertahankan apa adanya.

## 7. Ringkasan JSON

```json
{
  "orders_rows": 9994,
  "unique_orders": 5009,
  "unique_customers": 793,
  "unique_products": 1862,
  "returns_rows": 296,
  "people_rows": 4,
  "unique_geo_keys": 632,
  "products_with_multiple_names": 32,
  "city_state_postal_conflicts": 11,
  "order_date_min": "2014-01-03",
  "order_date_max": "2017-12-30",
  "ship_date_max": "2018-01-05",
  "all_checks_passed": true
}
```

## 8. Reproduksi

```powershell
python scripts/profile_source.py
python scripts/profile_source.py | Select-String "orders_rows"
```

Script menulis ringkasan JSON ke stdout dan memperbarui laporan ini.
