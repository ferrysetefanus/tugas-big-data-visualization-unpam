#!/usr/bin/env python3
"""Profile the read-only Superstore workbook and write a markdown report.

Usage (from the repository root):

    python scripts/profile_source.py

The script reads the three source sheets (Orders, Returns, People), validates
the reference numbers from the project data contract, prints a JSON summary to
stdout, and regenerates ``docs/profiling-report.md``. The source workbook is
never modified.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = REPO_ROOT / "data" / "sample_-_superstore.xlsx"
REPORT_PATH = REPO_ROOT / "docs" / "profiling-report.md"

EXPECTED = {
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
}

CHECK_LABELS = {
    "orders_rows": "Baris Orders",
    "unique_orders": "Order ID unik",
    "unique_customers": "Customer ID unik",
    "unique_products": "Product ID unik",
    "returns_rows": "Baris Returns",
    "people_rows": "Baris People",
    "unique_geo_keys": "Kombinasi geo unik",
    "products_with_multiple_names": "Product ID dengan >1 nama",
    "city_state_postal_conflicts": "City-state dengan postal ganda",
    "order_date_min": "order_date minimum",
    "order_date_max": "order_date maksimum",
    "ship_date_max": "ship_date maksimum",
}


def date_str(value: Any) -> str:
    """Return an ISO date string for a pandas date-like value."""
    return pd.Timestamp(value).date().isoformat()


def distribution(series: pd.Series) -> dict[str, int]:
    """Return value counts sorted by count (descending) then label."""
    counts = series.value_counts(dropna=False)
    items = sorted(
        ((str(label), int(count)) for label, count in counts.items()),
        key=lambda item: (-item[1], item[0]),
    )
    return dict(items)


def profile_orders(orders: pd.DataFrame) -> dict[str, Any]:
    order_date = orders["Order Date"]
    ship_date = orders["Ship Date"]
    lead_time = (ship_date - order_date).dt.days

    geo = orders.assign(postal_code=orders["Postal Code"].astype(str))
    unique_geo_keys = int(
        geo[["City", "State", "postal_code"]].drop_duplicates().shape[0]
    )

    geo_groups = (
        geo.groupby(["City", "State"], dropna=False)
        .agg(
            postal_codes=("postal_code", lambda values: sorted(set(values))),
            rows=("postal_code", "size"),
        )
    )
    postal_conflicts: list[dict[str, Any]] = []
    for (city, state), row in geo_groups.iterrows():
        postal_codes = [str(code) for code in row["postal_codes"]]
        if len(postal_codes) > 1:
            postal_conflicts.append(
                {
                    "city": str(city),
                    "state": str(state),
                    "postal_codes": postal_codes,
                    "rows": int(row["rows"]),
                }
            )
    postal_conflicts.sort(key=lambda item: (item["city"], item["state"]))

    name_counts = orders.groupby("Product ID")["Product Name"].nunique()
    multi_name_ids = sorted(
        str(product_id)
        for product_id in name_counts[name_counts > 1].index
    )
    product_variants: list[dict[str, Any]] = []
    for product_id in multi_name_ids:
        subset = orders.loc[
            orders["Product ID"].astype(str) == product_id,
            ["Product Name", "Order Date", "Row ID"],
        ].sort_values(["Order Date", "Row ID"], kind="stable")
        names = sorted({str(name) for name in subset["Product Name"]})
        product_variants.append(
            {
                "product_id": product_id,
                "variant_count": len(names),
                "canonical_name": str(subset.iloc[0]["Product Name"]),
                "names": names,
            }
        )

    postal_lengths = {
        str(length): int(count)
        for length, count in sorted(
            orders["Postal Code"].astype(str).str.len().value_counts().items(),
            key=lambda item: int(item[0]),
        )
    }

    return {
        "orders_rows": int(len(orders)),
        "orders_columns": int(len(orders.columns)),
        "orders_null_cells": int(orders.isna().sum().sum()),
        "orders_duplicate_rows": int(orders.duplicated().sum()),
        "orders_duplicate_row_ids": int(orders["Row ID"].duplicated().sum()),
        "unique_orders": int(orders["Order ID"].nunique()),
        "unique_customers": int(orders["Customer ID"].nunique()),
        "unique_customer_names": int(orders["Customer Name"].nunique()),
        "unique_products": int(orders["Product ID"].nunique()),
        "unique_product_names": int(orders["Product Name"].nunique()),
        "unique_cities": int(orders["City"].nunique()),
        "unique_states": int(orders["State"].nunique()),
        "unique_postal_codes": int(orders["Postal Code"].nunique()),
        "unique_geo_keys": unique_geo_keys,
        "countries": sorted(str(value) for value in orders["Country"].unique()),
        "order_date_min": date_str(order_date.min()),
        "order_date_max": date_str(order_date.max()),
        "ship_date_min": date_str(ship_date.min()),
        "ship_date_max": date_str(ship_date.max()),
        "lead_time_days": {
            "min": int(lead_time.min()),
            "max": int(lead_time.max()),
            "mean": round(float(lead_time.mean()), 4),
            "p90": float(lead_time.quantile(0.9)),
        },
        "ship_before_order_rows": int((ship_date < order_date).sum()),
        "customers_with_multiple_names": int(
            (orders.groupby("Customer ID")["Customer Name"].nunique() > 1).sum()
        ),
        "customers_with_multiple_segments": int(
            (orders.groupby("Customer ID")["Segment"].nunique() > 1).sum()
        ),
        "sales_total": round(float(orders["Sales"].sum()), 4),
        "profit_total": round(float(orders["Profit"].sum()), 4),
        "quantity_min": int(orders["Quantity"].min()),
        "quantity_max": int(orders["Quantity"].max()),
        "discount_min": float(orders["Discount"].min()),
        "discount_max": float(orders["Discount"].max()),
        "products_with_multiple_names": len(product_variants),
        "product_name_variants": product_variants,
        "city_state_postal_conflicts": len(postal_conflicts),
        "postal_conflicts": postal_conflicts,
        "postal_code_lengths": postal_lengths,
        "distribution": {
            "ship_mode": distribution(orders["Ship Mode"]),
            "segment": distribution(orders["Segment"]),
            "region": distribution(orders["Region"]),
            "category": distribution(orders["Category"]),
            "sub_category": distribution(orders["Sub-Category"]),
        },
    }


def profile_returns(
    returns: pd.DataFrame, orders: pd.DataFrame
) -> dict[str, Any]:
    order_ids = set(orders["Order ID"].astype(str))
    return_order_ids = set(returns["Order ID"].astype(str))
    missing_order_ids = sorted(return_order_ids - order_ids)

    return {
        "returns_rows": int(len(returns)),
        "returns_columns": int(len(returns.columns)),
        "returns_null_cells": int(returns.isna().sum().sum()),
        "returns_duplicate_rows": int(returns.duplicated().sum()),
        "returns_unique_orders": int(returns["Order ID"].nunique()),
        "returns_duplicate_order_ids": int(returns["Order ID"].duplicated().sum()),
        "returns_missing_order_ids": missing_order_ids,
        "returns_matched_order_ids": len(return_order_ids & order_ids),
        "returns_returned_distribution": distribution(returns["Returned"]),
        "returns_has_date_column": bool(
            {"Order Date", "Ship Date"} & set(returns.columns)
        ),
    }


def profile_people(people: pd.DataFrame, orders: pd.DataFrame) -> dict[str, Any]:
    people_regions = sorted(str(value) for value in people["Region"].unique())
    order_regions = sorted(str(value) for value in orders["Region"].unique())

    return {
        "people_rows": int(len(people)),
        "people_columns": int(len(people.columns)),
        "people_null_cells": int(people.isna().sum().sum()),
        "people_duplicate_rows": int(people.duplicated().sum()),
        "people_unique_regions": int(people["Region"].nunique()),
        "people_one_per_region": bool(people["Region"].is_unique),
        "people_regions": people_regions,
        "people_regions_match_orders": people_regions == order_regions,
        "people": [
            {"person": str(row["Person"]), "region": str(row["Region"])}
            for _, row in people.sort_values("Region").iterrows()
        ],
    }


def build_summary() -> dict[str, Any]:
    if not SOURCE_PATH.is_file():
        raise FileNotFoundError(f"Source workbook not found: {SOURCE_PATH}")

    sheets = pd.read_excel(SOURCE_PATH, sheet_name=None)
    missing_sheets = {"Orders", "Returns", "People"} - set(sheets)
    if missing_sheets:
        raise ValueError(f"Missing source sheets: {sorted(missing_sheets)}")

    orders = sheets["Orders"]
    returns = sheets["Returns"]
    people = sheets["People"]

    summary: dict[str, Any] = {
        "source": {
            "file": "data/sample_-_superstore.xlsx",
            "size_bytes": int(SOURCE_PATH.stat().st_size),
            "sha256": hashlib.sha256(SOURCE_PATH.read_bytes()).hexdigest(),
            "sheets": list(sheets.keys()),
        }
    }
    summary.update(profile_orders(orders))
    summary.update(profile_returns(returns, orders))
    summary.update(profile_people(people, orders))

    checks = []
    for metric, expected in EXPECTED.items():
        actual = summary[metric]
        checks.append(
            {
                "metric": metric,
                "actual": actual,
                "expected": expected,
                "passed": actual == expected,
            }
        )
    summary["checks"] = checks
    summary["all_checks_passed"] = all(check["passed"] for check in checks)
    return summary


def fmt_int(value: int) -> str:
    return f"{int(value):,}".replace(",", ".")


def fmt_decimal(value: float, digits: int = 4) -> str:
    text = f"{float(value):,.{digits}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(count: int, total: int) -> str:
    if total == 0:
        return "0,0%"
    return f"{count / total * 100:.1f}".replace(".", ",") + "%"


def md_cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def status(passed: bool) -> str:
    return "LULUS" if passed else "GAGAL"


def render_distribution(title: str, counts: dict[str, int], total: int) -> list[str]:
    lines = [
        f"### {title}",
        "",
        "| Nilai | Baris | Persentase |",
        "|---|---:|---:|",
    ]
    for label, count in counts.items():
        lines.append(
            f"| {md_cell(label)} | {fmt_int(count)} | {fmt_pct(count, total)} |"
        )
    lines.append("")
    return lines


def render_report(summary: dict[str, Any]) -> str:
    source = summary["source"]
    orders_total = summary["orders_rows"]
    lines: list[str] = [
        "# Profiling Report — Superstore Source",
        "",
        "> Dokumen ini dihasilkan otomatis oleh `python scripts/profile_source.py`.",
        "> File sumber bersifat read-only dan tidak diubah oleh script.",
        "",
        "## 1. Sumber",
        "",
        "| Item | Nilai |",
        "|---|---|",
        f"| File | `{source['file']}` |",
        f"| Ukuran | {fmt_int(source['size_bytes'])} byte |",
        f"| SHA-256 | `{source['sha256']}` |",
        f"| Sheet | {', '.join(f'`{name}`' for name in source['sheets'])} |",
        f"| Status kontrak | **{status(summary['all_checks_passed'])}** |",
        "",
        "## 2. Angka acuan",
        "",
        "| Metrik | Hasil | Acuan | Status |",
        "|---|---:|---:|---|",
    ]

    for check in summary["checks"]:
        actual = check["actual"]
        expected = check["expected"]
        actual_text = (
            fmt_int(actual)
            if isinstance(actual, int) and not isinstance(actual, bool)
            else str(actual)
        )
        expected_text = (
            fmt_int(expected)
            if isinstance(expected, int) and not isinstance(expected, bool)
            else str(expected)
        )
        lines.append(
            f"| {CHECK_LABELS[check['metric']]} | {actual_text} | "
            f"{expected_text} | {status(check['passed'])} |"
        )

    lines.extend(
        [
            "",
            "## 3. Profil Orders",
            "",
            "| Metrik | Nilai |",
            "|---|---:|",
            f"| Baris | {fmt_int(summary['orders_rows'])} |",
            f"| Kolom | {fmt_int(summary['orders_columns'])} |",
            f"| Sel null | {fmt_int(summary['orders_null_cells'])} |",
            f"| Baris duplikat | {fmt_int(summary['orders_duplicate_rows'])} |",
            f"| Row ID duplikat | {fmt_int(summary['orders_duplicate_row_ids'])} |",
            f"| Order ID unik | {fmt_int(summary['unique_orders'])} |",
            f"| Customer ID unik | {fmt_int(summary['unique_customers'])} |",
            f"| Customer Name unik | {fmt_int(summary['unique_customer_names'])} |",
            f"| Product ID unik | {fmt_int(summary['unique_products'])} |",
            f"| Product Name unik | {fmt_int(summary['unique_product_names'])} |",
            f"| City unik | {fmt_int(summary['unique_cities'])} |",
            f"| State unik | {fmt_int(summary['unique_states'])} |",
            f"| Postal Code unik | {fmt_int(summary['unique_postal_codes'])} |",
            f"| Kombinasi geo unik (city, state, postal) | "
            f"{fmt_int(summary['unique_geo_keys'])} |",
            f"| Negara | {', '.join(summary['countries'])} |",
            f"| `order_date` | {summary['order_date_min']} s/d "
            f"{summary['order_date_max']} |",
            f"| `ship_date` | {summary['ship_date_min']} s/d "
            f"{summary['ship_date_max']} |",
            f"| `lead_time_days` min / max / mean / p90 | "
            f"{summary['lead_time_days']['min']} / "
            f"{summary['lead_time_days']['max']} / "
            f"{fmt_decimal(summary['lead_time_days']['mean'])} / "
            f"{fmt_decimal(summary['lead_time_days']['p90'], 1)} |",
            f"| Baris `ship_date < order_date` | "
            f"{fmt_int(summary['ship_before_order_rows'])} |",
            f"| Customer dengan >1 nama | "
            f"{fmt_int(summary['customers_with_multiple_names'])} |",
            f"| Customer dengan >1 segmen | "
            f"{fmt_int(summary['customers_with_multiple_segments'])} |",
            f"| Total Sales | {fmt_decimal(summary['sales_total'])} |",
            f"| Total Profit | {fmt_decimal(summary['profit_total'])} |",
            f"| Quantity min / max | {summary['quantity_min']} / "
            f"{summary['quantity_max']} |",
            f"| Discount min / max | {fmt_decimal(summary['discount_min'], 1)} / "
            f"{fmt_decimal(summary['discount_max'], 1)} |",
            "",
            "Distribusi panjang `Postal Code`: "
            + ", ".join(
                f"{length} digit = {fmt_int(count)} baris"
                for length, count in summary["postal_code_lengths"].items()
            )
            + ". Kolom sumber bertipe integer sehingga leading zero tidak tersedia; "
            "nilai disimpan apa adanya sebagai text di staging.",
            "",
            "## 4. Distribusi",
            "",
        ]
    )

    lines.extend(
        render_distribution(
            "Ship Mode", summary["distribution"]["ship_mode"], orders_total
        )
    )
    lines.extend(
        render_distribution(
            "Segment", summary["distribution"]["segment"], orders_total
        )
    )
    lines.extend(
        render_distribution(
            "Region", summary["distribution"]["region"], orders_total
        )
    )
    lines.extend(
        render_distribution(
            "Category", summary["distribution"]["category"], orders_total
        )
    )
    lines.extend(
        render_distribution(
            "Sub-Category", summary["distribution"]["sub_category"], orders_total
        )
    )

    lines.extend(
        [
            "## 5. Temuan kualitas data",
            "",
            "### 5.1 Product ID dengan lebih dari satu nama",
            "",
            f"Ditemukan **{summary['products_with_multiple_names']} Product ID** "
            "dengan lebih dari satu nama. Nama kanonik ditentukan dari "
            "`Order Date` paling awal; `Row ID` dipakai sebagai tie-breaker.",
            "",
            "| Product ID | Jumlah nama | Nama kanonik | Nama lain |",
            "|---|---:|---|---|",
        ]
    )
    for variant in summary["product_name_variants"]:
        other_names = [
            name for name in variant["names"] if name != variant["canonical_name"]
        ]
        lines.append(
            f"| {md_cell(variant['product_id'])} | {variant['variant_count']} | "
            f"{md_cell(variant['canonical_name'])} | "
            f"{md_cell('<br>'.join(other_names))} |"
        )

    lines.extend(
        [
            "",
            "### 5.2 City-state dengan postal ganda",
            "",
            f"Ditemukan **{summary['city_state_postal_conflicts']} pasangan "
            "(City, State)** dengan lebih dari satu Postal Code. Geo key memakai "
            "kombinasi `(city, state, postal_code)` sehingga menghasilkan "
            f"{fmt_int(summary['unique_geo_keys'])} kombinasi unik.",
            "",
            "| City | State | Jumlah postal | Postal Code | Baris |",
            "|---|---|---:|---|---:|",
        ]
    )
    for conflict in summary["postal_conflicts"]:
        lines.append(
            f"| {md_cell(conflict['city'])} | {md_cell(conflict['state'])} | "
            f"{len(conflict['postal_codes'])} | "
            f"{md_cell(', '.join(conflict['postal_codes']))} | "
            f"{fmt_int(conflict['rows'])} |"
        )

    lines.extend(
        [
            "",
            "### 5.3 Returns",
            "",
            "| Metrik | Nilai |",
            "|---|---:|",
            f"| Baris | {fmt_int(summary['returns_rows'])} |",
            f"| Kolom | {fmt_int(summary['returns_columns'])} |",
            f"| Sel null | {fmt_int(summary['returns_null_cells'])} |",
            f"| Baris duplikat | {fmt_int(summary['returns_duplicate_rows'])} |",
            f"| Order ID unik | {fmt_int(summary['returns_unique_orders'])} |",
            f"| Order ID duplikat | "
            f"{fmt_int(summary['returns_duplicate_order_ids'])} |",
            f"| Order ID ditemukan di Orders | "
            f"{fmt_int(summary['returns_matched_order_ids'])} |",
            f"| Order ID tidak ditemukan di Orders | "
            f"{len(summary['returns_missing_order_ids'])} |",
            "",
            "Nilai `Returned`: "
            + ", ".join(
                f"`{label}` = {fmt_int(count)}"
                for label, count in summary[
                    "returns_returned_distribution"
                ].items()
            )
            + ". Sheet `Returns` tidak memiliki kolom tanggal; `order_date` untuk "
            "`fact_returns` harus diambil dari `Orders`.",
            "",
            "### 5.4 People",
            "",
            "| Person | Region |",
            "|---|---|",
        ]
    )
    for person in summary["people"]:
        lines.append(f"| {md_cell(person['person'])} | {md_cell(person['region'])} |")

    lines.extend(
        [
            "",
            f"Jumlah baris: {fmt_int(summary['people_rows'])}; region unik: "
            f"{fmt_int(summary['people_unique_regions'])}; satu manager per region: "
            f"{'ya' if summary['people_one_per_region'] else 'tidak'}; region cocok "
            f"dengan Orders: "
            f"{'ya' if summary['people_regions_match_orders'] else 'tidak'}.",
            "",
            "### 5.5 Catatan kualitas lain",
            "",
            f"- Sel null: Orders {fmt_int(summary['orders_null_cells'])}, "
            f"Returns {fmt_int(summary['returns_null_cells'])}, "
            f"People {fmt_int(summary['people_null_cells'])}; baris duplikat: "
            f"Orders {fmt_int(summary['orders_duplicate_rows'])}, "
            f"Returns {fmt_int(summary['returns_duplicate_rows'])}, "
            f"People {fmt_int(summary['people_duplicate_rows'])}.",
            f"- Baris dengan `ship_date < order_date`: "
            f"{fmt_int(summary['ship_before_order_rows'])}.",
            f"- Customer dengan lebih dari satu nama: "
            f"{fmt_int(summary['customers_with_multiple_names'])}; lebih dari satu "
            f"segmen: {fmt_int(summary['customers_with_multiple_segments'])}.",
            f"- Negara: {', '.join(summary['countries'])}.",
            f"- Sebanyak {fmt_int(summary['postal_code_lengths'].get('4', 0))} "
            "baris memiliki Postal Code 4 digit karena sumber menyimpannya sebagai "
            "integer; leading zero tidak dapat direkonstruksi.",
            "",
            "## 6. Implikasi untuk DDL/ETL",
            "",
            "- `dim_geo`: target 632 baris, natural key `(city, state, postal_code)`.",
            "- `dim_product`: target 1.862 baris; nama kanonik dari `order_date` "
            "paling awal; simpan `variant_count`.",
            "- `dim_customer`: target 793 baris.",
            "- `dim_date`: harus mencakup 2014-01-01 s/d 2018-01-31 karena "
            "`ship_date` maksimum 2018-01-05.",
            "- `fact_sales`: target 9.994 baris; `fact_returns`: target 296 baris.",
            "- Staging menyimpan semua kolom sebagai text; Postal Code 4 digit "
            "dipertahankan apa adanya.",
            "",
            "## 7. Ringkasan JSON",
            "",
            "```json",
            json.dumps(
                {
                    "orders_rows": summary["orders_rows"],
                    "unique_orders": summary["unique_orders"],
                    "unique_customers": summary["unique_customers"],
                    "unique_products": summary["unique_products"],
                    "returns_rows": summary["returns_rows"],
                    "people_rows": summary["people_rows"],
                    "unique_geo_keys": summary["unique_geo_keys"],
                    "products_with_multiple_names": summary[
                        "products_with_multiple_names"
                    ],
                    "city_state_postal_conflicts": summary[
                        "city_state_postal_conflicts"
                    ],
                    "order_date_min": summary["order_date_min"],
                    "order_date_max": summary["order_date_max"],
                    "ship_date_max": summary["ship_date_max"],
                    "all_checks_passed": summary["all_checks_passed"],
                },
                indent=2,
                ensure_ascii=False,
            ),
            "```",
            "",
            "## 8. Reproduksi",
            "",
            "```powershell",
            "python scripts/profile_source.py",
            "python scripts/profile_source.py | Select-String \"orders_rows\"",
            "```",
            "",
            "Script menulis ringkasan JSON ke stdout dan memperbarui laporan ini.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    summary = build_summary()
    REPORT_PATH.write_text(render_report(summary), encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    if not summary["all_checks_passed"]:
        failed = [
            f"{check['metric']}: expected {check['expected']!r}, "
            f"got {check['actual']!r}"
            for check in summary["checks"]
            if not check["passed"]
        ]
        print(
            "ERROR: data contract mismatch: " + "; ".join(failed),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
