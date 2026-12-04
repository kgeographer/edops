# whgm WO-04 item 2: values read, and a proposed table layout

4 Dec 2026. For Karl and Opus, before anything is built. No tables made, no code changed.

## What the profile reads from the two calls
Traced over 61 profiles (the 50 WO-01 basins, Cusco, Iquitos, the sample places). A branch none of them took could read more.

| From | Read |
|---|---|
| `/api/signature` values | 33 basin values (below), plus `elev_point` and the elevation source fields (point) |
| `/api/areas` | `scope.hybas_id`; for its 52 rows, `variable` and `status`; `representative_raw` for `land_cover_name` |
| `/api/areas` percentiles and scores | **none** |

The 33: aridity, precip_yr, temp_yr (each also `_upstream`); karst, cropland_extent, pasture_extent, wet_pct_grp1, wet_pct_grp2 (each also `_upstream`); coast_flag, dist_sink, eco_id, ecoregion, elev_max, elev_min, endorheic, lith_class, pct_clay, pct_sand, pct_silt, permafrost_extent, pop_density, pre_concentration, pre_mm_monthly, slope_avg, tmp_dc_monthly.

**Why `areas` is slow:** it ranks each continuous variable against all 16,397 basins on every request. The profile uses those ranks only indirectly: a row's `status` is `outside_active_domain` when a zero-aware variable (12 of them) scores zero. The store therefore needs no percentiles, only the status.

## Proposed tables (new schema `profile`; all additive)
Every table has `level` and `hybas_id`.

| Table | Columns | Notes |
|---|---|---|
| `basin_facts` | `sig` jsonb: **all** band A–E signature items; `row_status` jsonb: the 52 (variable, status), in order; `land_cover_name`; `ring` jsonb: the 17 ring variables plus mean elevation and forest share, with missing marked; `sub_area`, `up_area`; `lake_pct`; `glc_shares` jsonb; `zone_code`, `zone_name`; `coast_outline_km` | one row per basin |
| `neighbours` | `nb_id`, `shared_km`, `nb_area_km2`, `ord` | `ord` keeps today's order |
| `flow` | `nb_id`, `flow_class` | |
| `eco_shares` | `eco_id`, `eco_name`, `share` | |
| `river_lengths` | `ord_flow`, `max_km`: the longest single reach inside the basin | `OWN_MIN_KM` applied at request time |
| `build` | table, level, built_at, source versions, script commit | stamps, once per table rather than per row |

Still live at request time: basin resolution, elevation, the point's ecoregion, the coast distance from the point, the river reach distances, Wikipedia and One Earth links.

## Choices to confirm
1. **Store all A–E items, not only the 33.** Then a template or rule that starts reading another value needs no rebuild, which is the work order's goal.
2. **Store `status` as the engine reports it.** This is the one stored judgement ("values, not verdicts"). The alternative is to repeat the engine's rule in the profile code, which could drift from it. Cost: if the engine's rule changes, rebuild `basin_facts`.
3. **No percentiles.** The work order lists "global percentile the templates read"; they read none.
4. **No bearing** in `neighbours`. The work order lists it; nothing in the generator reads it.

## Build
- Use the engine's and the signature's own code to produce `sig` and `row_status`, so values and types (5 against 5.0) match today's. One at a time through `areas` would be about 5 hours here (16,397 × 1.16 s); ranking once for all basins and then assembling each row should be much faster. **Not measured.** The signature code queries by point, so I still need to check how to run it by basin.
- Order: trial on 200 basins, compare text, report times and sizes, then the full build.
- `river_lengths` is the build I can least estimate (8.5 million reaches against 16,397 basins).
