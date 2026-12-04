# ISSUE-010 — `dim_geo` + `dim_ship_mode` + `dim_region_manager`

| Field | Value |
|---|---|
| Phase | 3 |
| Status | TODO |
| Depends on | 007 |
| Blocks | 011 |

## Context

Tiga dimensi referensi. Geo memakai key gabungan `(city, state, postal_code)` karena
11 pasangan city-state memiliki lebih dari satu postal code. SLA disimpan di
`dim_ship_mode` agar dapat diubah tanpa mengubah ETL.

## Scope

**In:** pipeline `dim_geo` (632), `dim_ship_mode` (4), `dim_region_manager` (4).
**Out:** fact, view.

## Files

- `hop/pipelines/08_load_dim_geo.hpl` (baru)
- `hop/pipelines/09_load_dim_ship_mode.hpl` (baru)
- `hop/pipelines/10_load_dim_region_manager.hpl` (baru)

## Implementation Notes

### Geo
- Sumber `stg.orders_raw`.
- Unique `(city, state, postal_code)`; target **632** (bukan 631 — ada postal code
  yang dipakai dua city/state).
- Kolom: `city, state, postal_code, region, country`.
- Jangan menormalkan postal ke satu nilai per kota.

### Ship mode
- Sumber distinct `ship_mode` dari `stg.orders_raw`.
- Target 4: Same Day, First Class, Second Class, Standard Class.
- `sla_days`: 0, 2, 3, 5.
- Gunakan `Value Mapper` atau lookup native; jangan hardcode di SQL.

### Region manager
- Sumber `stg.people_raw` (4 baris).
- Kolom: `region`, `person`.

- Urutkan natural key sebelum output agar surrogate key deterministik.
- Maksimum 8 transform per pipeline.

## Acceptance Criteria

- [ ] `dwh.dim_geo` = 632 baris, unik per `(city,state,postal_code)`.
- [ ] `dwh.dim_ship_mode` = 4 baris dengan SLA 0/2/3/5.
- [ ] `dwh.dim_region_manager` = 4 baris, satu per region.
- [ ] Semua region di `dim_geo` ada di `dim_region_manager`.
- [ ] Tidak ada `NULL` pada natural key.
- [ ] Rerun setelah truncate menghasilkan count sama.

## Verification

```powershell
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "TRUNCATE dwh.dim_geo, dwh.dim_ship_mode, dwh.dim_region_manager RESTART IDENTITY CASCADE;"
.\scripts\hop-run.ps1 -File pipelines/08_load_dim_geo.hpl
.\scripts\hop-run.ps1 -File pipelines/09_load_dim_ship_mode.hpl
.\scripts\hop-run.ps1 -File pipelines/10_load_dim_region_manager.hpl
docker compose -f docker/docker-compose.yml exec -T postgres psql -U dwh -d superstore_dwh -c `
  "SELECT count(*) FROM dwh.dim_geo;
   SELECT ship_mode, sla_days FROM dwh.dim_ship_mode ORDER BY sla_days;
   SELECT count(*) FROM dwh.dim_region_manager;"
```

## Agent Prompt

> Kerjakan ISSUE-010. Muat skill `superstore-analytics` dan `apache-hop-development`.
> Buat tiga pipeline dimensi referensi. Geo memakai key gabungan city/state/postal
> tanpa normalisasi. Ship mode memetakan SLA 0/2/3/5 dengan transform native.
> Region manager dari sheet People. Verifikasi count, unique, dan SLA.

## Definition of Done

- [ ] Semua acceptance criteria terpenuhi.
- [ ] Verification lulus.
- [ ] `issues/README.md` diperbarui.
- [ ] Commit `feat(etl): build geo, ship mode, and region manager dimensions`.
