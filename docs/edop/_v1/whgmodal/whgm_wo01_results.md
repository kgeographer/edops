# whgm WO-01 results: profile on request, smell test

1 and 2 Dec 2026. Spec `whgm_wo01_profile-on-request.md`; one-page summary `whgm_wo01_summary.md`. Branch `whgmodal` (from `v1`), commits `6b91c41`, `2334feb`, `c7cf1c3`, `40b6c54`, `d90ff51` and the estimator commit. Local machine only. Tests after the changes: `pytest -m whg` 42 passed, `tests/dashboard/test_edge_cases.py` 15 passed, no warnings; the full suite was not run (not a merge gate).

## How it was measured

- **Sample.** 50 Level 06 basins that are in none of the generator's saved tables (pairs, flow, ring, river) and are not one of the ten sample places: 10 large (top decile by `sub_area`), 10 coastal, 30 other, chosen by md5 of the id. The point is a point inside the basin (`ST_PointOnSurface`). Every point resolved to its own basin; no basin failed.
- **What a "profile request" is here.** The generator's own path (`build_facts`, `fill_units`, `build_record`) run by `scripts/edop/whgmodal/whgm_wo01_time_profile.py` against the local server, with timers on its calls. There is no profile route for arbitrary basins yet (`/api/profile` serves the ten samples), so this is the cost of the generator, not of a finished endpoint. The generator reaches the engine through two HTTP calls to the local app; an in-process route would not pay the HTTP part (not measured).
- **Warm-up.** The first request after idle costs 13 to 15 s (4.6 s in the first trial); one warm-up request precedes each run and is not counted.

## Item 1: as built

| stage | median | p90 | max |
| --- | --- | --- | --- |
| `/api/signature` (includes point elevation, an external call) | 0.35 s | 0.41 s | 0.67 s |
| `/api/areas` (single basin) | 1.22 s | 1.30 s | 1.40 s |
| ecoregion shares (`wo08_units.eco_shares`) | 0.02 s | 3.37 s | 14.18 s |
| coast, point ecoregion, other lookups | under 0.05 s | | |
| rules and record | 0.17 s | 0.19 s | 0.25 s |
| **whole request** | **1.82 s** | **5.20 s** | **15.95 s** |

- 9 of 50 requests exceeded 3 s, all through the ecoregion query, in large and coastal basins about equally.
- **Without the sample-only tables, 13 to 16 units per basin are not filled** (median 14): the ring comparisons (S2.3, S5.2, S6.3, S6.5), neighbours and flow (S6.2), rivers (S3.1, S3.3) and the OpenStreetMap credit (S8.osm). The rest are the rules' own silences (no karst, no lakes, UNEP caveats, and so on). Nothing errors; the text is shorter. The ring call (about 9 s at Level 06) never ran, because the generator reads the ring from a CSV.

## Item 2: fixes, each measured on the same 50

**2a. Index and ecoregion query.**
- An index on `basin06.hybas_id` did nothing at Level 06 (slowest basin 14.1 s with and without). The primary key of `basin06` and `basin08` is a surrogate `id`; the query already picks the basin first.
- The cost is `ST_MakeValid` run on every request for the invalid ecoregion polygons (8 of the 14 s in the slowest basin; the intersection itself takes 0.02 s). 69 of 847 polygons in `gaz."Ecoregions2017"` are invalid (ring self-intersection), 21 of them with more than 100,000 vertices. The polygons are the RESOLVE release (Dinerstein et al. 2017, CC BY 4.0); the original shapefile in `data/Ecoregions2017_OE` has the same 69, so the defect is in the source, not in our load. OneEarth's email gives the same file for its "Ecoregions" layer.
- Repair check (`whgm_wo01_eco_repair_check.py`, read-only): all 69 valid after `ST_MakeValid`, bounding box and part count unchanged, area change below 0.00005%, 1 to 360 vertices added (median 3).
- Fix, chosen by Karl: `gaz."Ecoregions2017".geom_valid` (all 847 rows; invalid ones repaired, valid ones copied) with GiST index `idx_ecoregions2017_geom_valid`; `geom` untouched; table 206 MB to 413 MB with indexes; build 39 s (`whgm_build_ecoregion_geom_valid.py`). `wo08_units.SHARES_SQL` and `NEXT_SQL` read `geom_valid`. Against the original queries on 59 basins (the 50 and the ten sample places): same ecoregions in the same order, zero difference in share and in km; shares query 59.5 s to 1.5 s, nearest-ecoregion query 42.6 s to 3.5 s (`whgm_wo01_geom_valid_compare.py`).

**2b. Neighbour comparisons from per-basin values.** No `basin06_scores` table is needed. The ring rules read only each member's raw value and status, never the percentile scores; the 9 s of the ring call was a full signature (global ranks included) per neighbour. `scripts/edop/whgmodal/ring_now.py` builds the saved table's rows at request time: the engine's own ring query (`ST_Touches`, shared km to 0.01), each member's values from `v_basin06_persist_rev2` (missing where the `basin06` base column holds -9999, as the engine decides; columns from the engine's catalog), `ele_mt_sav` and `for_pc_sse` from `basin06`. About 4 ms per basin.
- Against the saved ring table, all 315 basins it covers: neighbour sets, areas and pair counts identical (307 basins have pairs); 35,609 of 35,613 values identical. The 4 differences are mean elevations below sea level (-1 to -9 m): the saved table (9 Nov) was built under the old `v >= 0` rule that WO-08 (`da7fe2f`) replaced with "missing only when -9999". None is a sample place.

**2c. Flow from `next_down`.** `scripts/edop/whgmodal/flow_now.py` follows `next_down` from the core and the neighbour, stopping at virtual links (sink, `endo = 2`, with `next_down` set), as WO-03's `flow_real` did; the 16,397-row topology is read once (0.06 s) and kept in memory. Identical to the saved table on all 1,739 pairs; under 0.1 ms per core. The saved table's `flow_real` is the column the generator reads.

**Text check.** The ten sample places built with request-time neighbours, ring and flow are word for word identical to the saved-table versions, section by section and unit by unit (`whgm_wo01_text_check.py`).

**Stage times on the same 50 basins (median / p90 / max, seconds).**

| stage | as built | after 2a | after 2b and 2c |
| --- | --- | --- | --- |
| `/api/signature` | 0.35 / 0.41 / 0.67 | 0.35 / 0.47 / 0.70 | 0.42 / 0.69 / 0.99 |
| `/api/areas` | 1.22 / 1.30 / 1.40 | 1.17 / 1.19 / 1.24 | 1.16 / 1.24 / 1.36 |
| ecoregion shares | 0.02 / 3.37 / 14.18 | 0.02 / 0.04 / 0.11 | 0.02 / 0.04 / 0.12 |
| ring, neighbours, flow | not run (no ring values) | not run | 0.02 / 0.03 / 0.03 |
| rules and record | 0.17 / 0.19 / 0.25 | 0.17 / 0.19 / 0.20 | 0.19 / 0.21 / 0.24 |
| **whole request** | **1.82 / 5.20 / 15.95** | **1.76 / 1.86 / 2.13** | **1.87 / 2.10 / 2.50** |

- Requests over 3 s: 9, 0, 0. Target (p90 under 3 s, point lookups included) met from 2a on, and with the neighbour sentences switched on.
- Units not filled per basin (median): 14, 14, 10. With 2b and 2c, S6.2 speaks for 49 of 50 basins, S2.3 for 44, S5.2 for 41, S6.5 for 23, S6.3 for 15; the remaining silences are the rules' own (fewer than three neighbours, no clear extreme, counts not stated).
- Of the 1.87 s median, about 1.6 s is the two engine calls; everything else is about 0.3 s.
- `/api/signature` read slower in the last run (p90 0.69 s against 0.41 to 0.47 s). That stage did not change; probably the external elevation call; not verified.

## Item 3: WHG's other call, `/api/signature?scope=basin`

Five of the 50 basins whose area GEDA's cells cover (18 of the 50 do), picked for spread in cell count (47, 20, 19, 10 and 8 cells). Each at both levels, three cases (bands A–E; ABCDET with 1500–1599; ABCDET with 1100–1599, both spans inside GEDA's years and LMR's), each request three times. **Warm:** the basin's own interior point, repeated, so the route's in-process elevation cache (512 entries, per worker) is warm. **Cold:** a fresh interior point for every request, so the elevation lookup is not cached, as for a new place from WHG (the Level 08 basin then varies with the point). Medians over the five basins, seconds; sizes in KB.

| level | case | warm | cold | slowest cold median | size (median, max) |
| --- | --- | --- | --- | --- | --- |
| 6 | bands A–E | 0.05 | 0.40 | 0.43 | 31, 52 |
| 6 | + Band T, 100 years | 0.12 | 0.49 | 1.10 | 49, 70 |
| 6 | + Band T, 500 years | 0.14 | 0.49 | 0.56 | 115, 136 |
| 8 | bands A–E | 0.05 | 0.43 | 0.94 | 16, 23 |
| 8 | + Band T, 100 years | 0.28 | 0.66 | 0.72 | 31, 42 |
| 8 | + Band T, 500 years | 0.30 | 0.65 | 0.95 | 98, 102 |

- No HTTP errors in 180 requests. GEDA came back `ok` (and the T block `ok`) in all 40 Band T cases, 20 warm and 20 cold (the state is read from the last of the three repeats).
- The cold-warm gap is the external point-elevation call: timed directly on eight fresh points, median 0.33 s, max 0.39 s (the spec's 0.4 s).
- A longer span costs little time and much size: at Level 08, 500 years is about 0.65 s and 98 KB against 31 KB for 100 years.
- One unexplained outlier: the first cold request (Level 06, bands A–E, the largest basin) took 12.9 s; nothing like it in the other 89 cold requests. It resembles the 13 to 15 s first request after idle; the direct elevation test did not reproduce it.

## Item 4: tables that do not depend on content (estimate only; nothing built)

Sample of 300 random Level 06 basins; per basin the time and row count of the request-time step; total is the mean times 16,397 (one basin at a time, so an upper bound for a set-wise build, which was not measured). Size is row payload from `pg_column_size` plus 24 bytes tuple header and 4 bytes item pointer, without indexes.

| table | rows per basin | time per basin (mean / p90 / max) | build, one at a time | rows | size |
| --- | --- | --- | --- | --- | --- |
| neighbours (touching basins, shared km, area) | 5.73 | 5.8 / 10.5 / 29 ms | 1.6 min | ~94,000 | ~7 MB |
| flow (class of each neighbour) | 5.73 | 0.02 / 0.04 / 0.3 ms | seconds | ~94,000 | ~7 MB |
| ecoregion shares | 1.93 | 24.6 / 35.9 / 104 ms | 6.7 min | ~32,000 | ~2 MB |
| all three | | | about 8 min | | about 16 MB |

None of the three has to be built for the target: together they add about 0.05 s to a request. The part that remains is the two engine calls (about 1.6 s), which the "basin facts" table of `profile-store-design-fable.md` would replace; it was not estimated here.

## Local machine against the server

Not measured. The code and database engine are the same; what would differ is the server's CPU and PostgreSQL/PostGIS tuning (which scale the database stages: ecoregion shares, neighbours, ring), the network path of the elevation call (probably similar), the elevation cache (per worker, so a repeat point hits only when the same worker serves it), and nginx's 6-hour `/api/` cache (helps repeat identical URLs only, not new places). A first request after a restart or idle period should be expected to cost 10 s or more until it is understood (see Needs attention).

## What changed in the repo and database

- **Generator:** `scripts/edop/whg/wo08_units.py`: `SHARES_SQL` and `NEXT_SQL` read `geom_valid` (`invalid_ids` kept for the finished WO-01 measuring scripts). The generator otherwise still reads the saved ring, pair, flow and river tables; `ring_now.py` and `flow_now.py` are used only by the timing and comparison scripts, not yet by the generator or any route.
- **New in `scripts/edop/whgmodal/`:** `ring_now.py`, `flow_now.py`; `whgm_wo01_time_profile.py` (the timing script; `now` mode builds the request-time inputs), `whgm_wo01_time_signature.py`, `whgm_wo01_estimate_tables.py`; the checks `whgm_wo01_ring_compare.py`, `whgm_wo01_flow_compare.py`, `whgm_wo01_text_check.py`, `whgm_wo01_geom_valid_compare.py`, `whgm_wo01_eco_repair_check.py`, `whgm_wo01_eco_index.py`; the build `whgm_build_ecoregion_geom_valid.py`. Raw output in `output/edop/whgmodal/wo01/` (gitignored).
- **Local database (additive):** `gaz."Ecoregions2017".geom_valid` and `idx_ecoregions2017_geom_valid`; `idx_basin06_hybas_id` (see below). The timing runs left rows in the local `public.query_log` (untagged API calls).

## Needs attention

1. River names and credit still come from a table that exists only for the sample places: S3.1, S3.3 and the OpenStreetMap credit are unfilled for all 50 basins; a request-time river lookup or a built table is not estimated here.
2. `geom_valid` and its index must be on the server database before any deploy that reads them (the table grows from 206 MB to 413 MB with indexes).
3. `idx_basin06_hybas_id` (local only) did nothing at Level 06: drop it unless Level 08 work needs it (`basin08` has no `hybas_id` index either; Level 08 was not tested).
4. The saved ring table has four out-of-date elevations (basins below sea level); it matters only if that table is used again.
5. The point-in-ecoregion lookup (`build_facts`, WO-05) still reads the raw `geom`; not changed, not tested against `geom_valid`.
6. `Subrealm2023` and `Realm2023` each hold one invalid polygon; not examined.
7. Two ecoregion polygons disagree with the shapefile's own `SHAPE_AREA` attribute before and after repair (Kinabalu montane alpine meadows -86%, East African montane forests -0.28%); not chased.
8. Eight database sessions from localhost had sat "idle in transaction" for 19 to 23 days and blocked an `ALTER TABLE` for 22 minutes; I ended them at Karl's request; the owner is unknown (dev server pool or a notebook kernel), and any DDL will hang the same way, the v1 deploy's included.
9. An unexplained 12.9 s first request in the cold signature run, and a 13 to 15 s first request after idle in the item 1 warm-ups.
10. `/api/signature` p90 rose from 0.41 to 0.69 s in the last item 1 run; unverified (external elevation call).
11. Nothing was timed on the server, and the generator's two HTTP calls to the app are not what an in-process route would do; the real route will differ.
12. The source registry and the terms sent to Stephen should name RESOLVE / Dinerstein et al. 2017 for the ecoregion polygons and names; OneEarth supplies the bioregion layers above them.
13. Profiles are Level 06 only (Stephen's Level 08 requests get the parent basin's profile); Level 08 generation was not measured.

## Gate

Karl reads the tables and decides whether profiles generated on request can go to Stephen's alpha, or which tables need building first. The measurements say the generator's cost is no longer in any table the WO named; what is left is the two engine calls, and the river units that exist only for the sample places.
