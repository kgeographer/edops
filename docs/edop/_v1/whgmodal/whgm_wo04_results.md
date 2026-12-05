# whgm WO-04: results

5 Dec 2026, branch `larder`. The Level 6 profile store (schema `profile`): built, read by `/api/profile`, and measured on the server. The alpha service is unchanged.

## Server: before and after
52 points (the 50 WO-01 basins, Cusco, Iquitos), timed in-process on the server the same day (5 Dec), read-only, river time limit raised so the lookup is timed whole. "Before" is the alpha's code; "after" is `larder` reading the store, from a separate copy. Network and web server time are not included. Seconds.

| Stage | before median | before p90 | before max | after median | after p90 | after max |
|---|---|---|---|---|---|---|
| total | 2.62 | 2.84 | 3.38 | **0.34** | **0.49** | **0.80** |
| elevation call | 0.13 | 0.15 | 0.41 | 0.14 | 0.16 | 0.38 |
| store read | - | - | - | 0.01 | 0.01 | 0.01 |
| signature (without elevation) | 0.08 | 0.08 | 0.09 | - | - | - |
| areas | 1.91 | 2.01 | 2.07 | - | - | - |
| neighbours and flow | 0.06 | 0.08 | 0.08 | - | - | - |
| rivers | 0.13 | 0.39 | 0.91 | 0.08 | 0.14 | 0.55 |
| ecoregion shares | 0.06 | 0.10 | 0.26 | - | - | - |
| other lookups | 0.12 | 0.24 | 0.34 | 0.04 | 0.11 | 0.17 |
| rules (writing the text) | 0.08 | 0.09 | 0.10 | 0.04 | 0.05 | 0.05 |

- Points over 1 s: 52 before, 0 after.
- Elevation answered by OpenTopoData for all 52, with nothing saved, so these are first requests. A repeat should be about total less elevation (about 0.2 s; arithmetic, not measured).
- The 4 Dec "before" run gave median 2.79, p90 3.19, max 3.63 (12 points over 3 s; 2 on 5 Dec), mostly rivers (0.31 against 0.13): expect run-to-run variation.
- The rules stage halved on the server although its code did not change. Cause not established.

Laptop, for reference: total median 1.91 before (4 Dec), 0.25 after. The "after" run's elevations were already saved (0.03 s), so it is not a first-request figure.

## Same text
`whgm_wo04_compare_text.py`: 63 places (ten samples, the 52 timing points, a moved point) x Levels 6 and 8 x with and without a name = 252 cases; river time limit off; the whole response with `explain=true`.

| Where | Compared | Same | Differ |
|---|---|---|---|
| Laptop | code before WO-04 (`2567eab`) against the new code computing live | 252 | 0 |
| Laptop | code before WO-04 against the store | 252 | 0 |
| Server | new code computing live against the store (elevation fixed) | 252 | 0 |

- **Differences found: none.** Left out of the comparison: the timestamps (`generated`, `citation`) and `explain.provenance` (script commit stamps).
- 4 cases are the no-basin sample, refused alike; 4 are moved points; 56 (laptop) carry a river sentence; no store fallbacks.
- Both sides read the same elevation figure, so the 25 m allowance was never used; the check says nothing about how far the two elevation services differ.
- The fallback is covered by tests, not by this check. 63 places, not all basins.

## Build
Laptop. Times are from separate runs, summed; no failures.

| Table | Rows | Time | Size (laptop) |
|---|---|---|---|
| basin_facts | 16,397 | 26.2 min | 68 MB |
| neighbours | 91,298 | 1.1 min | 11 MB |
| flow | 91,298 | 4 s | 10 MB |
| eco_shares | 31,449 | 6.3 min | 5 MB |
| river_lengths | 65,073 | 7.7 min | 7 MB |

About 41 minutes and 101 MB in all (97 MB on the server). The dump is 11 MB; the load took about 2 s. Rebuild: `python -m scripts.edop.whgmodal.whgm_wo04_build_store [--table NAME ...]`; a table is replaced in one transaction.

## What the profile reads, and what is stored
- From the two calls it reads 33 signature values, the point elevation, and for 52 variables their status and the land cover name. It reads **no percentiles and no bearing**, so none are stored (the work order listed both). All band A to E items are stored, so a template that starts reading another needs no rebuild.
- The ring values are kept in their own block (`basin_facts.ring`): the signature items lack mean elevation and forest share, and clay, sand and silt (9 of 200 basins) and slope (2) differ between the two, probably missing-data markers (not checked).
- `status` is stored as the engine reports it. For the 12 zero-aware variables `outside_active_domain` means "value is 0, or the smallest positive value" (all 16,397 basins), so karst or wetland at 1% is flagged. Existing engine behaviour, also live; not changed.
- Storing river lengths saves little: the query it replaces had a median of 0.02 s (laptop).
- Basins with no rows, causes checked (none looks like a data fault):
  - **No neighbours (284):** all coastal; none intersects any other basin (islands and other separate polygons; median 26 km to the next).
  - **No ecoregion shares (49):** none intersects an ecoregion polygon. 28 are coastal; the other 21 are mostly lake (for example 100% lake in the East African lakes, Lake Michigan, the Aral).
  - **No river reach (94):** all coastal and small (median 15 km², largest 286); not mainly dry places (median 1,131 mm of rain a year).

## How the route uses the store
- A basin in the store is read from it; point elevation, the point's ecoregion, river distances, the point-to-coast distance and the links stay live. Relief range and position are not recalculated: the profile never reads them (register row).
- A basin missing from the store, or a store that cannot be read, is computed as before and says so. Every response carries `store_fallback` (true or false; true also when the store is switched off) and `store_built` (the oldest table's build date, or null when computed live); `smoke_alpha.sh` prints the date. This makes an old store visible; it does not detect one.
- `EDOPS_PROFILE_STORE=off` computes every profile live.

## Point elevation
- `profile.point_elevation` saves each successful answer (coordinates to 5 decimals), no expiry; `/api/signature` uses it too. Failures are neither saved nor, since 5 Dec, cached in memory, so during an outage of both services each request waits on them again. The build never empties it. Its row count is the number of distinct places queried, our own checks included.
- Two calls for a new place made at the same moment can both miss.
- **API limits from the server:** two back-to-back requests (5 Dec, 03:18 UTC) both returned 200, with no rate-limit headers. The 1 a second and 1,000 a day are OpenTopoData's published limits, **not observed**.

## Where Level 06 is written in (not changed)

| File (lines) | What is fixed at Level 6 |
|---|---|
| `wo04_fill.py` (287-288, 336) | the old HTTP calls; basin area from `basin06` |
| `wo06_rings.py` (63, 70, 92) | the saved ring table's builder, not used by the route |
| `wo10_profiles.py` (106, 117) | the signature link; the monthly block's `level` |
| `wo07_classes.py` (96, 104) | land cover and climate zone lookups |
| `wo07_rivers.py` (43, 133) | own-basin river query; finding the point's basin |
| `wo08_units.py` | lake share, ecoregion shares, snapping, coast |
| `ring_now.py` | neighbours, ring values, variable catalog |
| `flow_now.py` | flow topology |
| `profile_request.py` | both calls, the parent-basin step, `level_served`, the Level 8 note |
| `store_now.py` | `LEVEL = 6` |
| `whgm_wo04_build_store.py` | its own queries; refuses other levels |
| `routes_dashboard.py` | refuses other levels for stored sample records |

Line numbers are as of `96585f3`.

## Tests
Full suite on `larder`, 5 Dec: **1110 passed, 60 skipped** (the live-server tests), 11 min 11 s. New: `tests/test_whg_profile_store.py` (store against live, fallback, river order), `tests/test_whg_elevation_cache.py`, `tests/test_whg_profile_build.py` (rebuild into a schema of its own). They need the built store. After the later changes (`store_fallback`, `store_built`, failed lookups not cached) the non-browser tests were rerun: 990 passed, 61 skipped; the browser tests were not.

## Level 8: not delivered, and why

**For Opus: to be taken into the draft response to Stephen (WHG), which Opus and Karl write.** WHG will request Level 8. The route delivers the profile of the Level 6 parent basin and says so (`level_requested`, `level_served`, `level_note`). Stephen will want to know why.

**Status.** Level 8 profiles are not built or tested. A test is called for, to be done after WO-04 (Karl, 5 Dec). Sign-off on the template wording is still pending; Karl has decided not to let that hold the work back. The Level 8 template will differ from the Level 6 one.

### CC's assessment (5 Dec)

**Build cost: a rough figure, not an estimate.** Level 8 has 190,675 basins against 16,397 (11.6 times). Scaled straight, the Level 6 build (41 minutes, 101 MB) becomes about 8 hours and 1.2 GB. The time could be off either way:
- `basin06` and `basin08` have no index on `hybas_id`, so lookups by id would get much slower at Level 8 unless one is added.
- Smaller basins mean cheaper geometry work for rivers, ecoregions and borders.
- The one-time ranking for `basin_facts` has to hold all Level 8 basins in memory.
- A 200-basin trial would give a real figure.

**Engineering: modest, not only the build script.** The build calls the generator's own functions, which name `basin06`. A level parameter has to pass through `wo04_fill`, `wo06_rings`, `wo07_classes`, `wo07_rivers`, `wo08_units`, `wo10_profiles`, `ring_now`, `flow_now`, `store_now`, `profile_request`, the build script and `routes_dashboard`. Not verified: that the engine and signature code behave the same at Level 8 inside this build.

**The larger question is whether the text is right.** Rules and wording were developed on Level 6 basins (about 8,000 km² on average; Level 8 about 700):
- Water provenance treats upstream areas under 500 km² as small, which would catch far more basins.
- "More than 1 km of river inside the basin" and "an ecoregion covering 10%" mean something different at that size.
- Neighbour comparisons would describe a much more local area.
- There is no reference to compare Level 8 text against. It has to be read and judged.

Not checked: whether other template wording or thresholds assume Level 6.

**Suggested first step:** a separate, small work order: pass the level through, generate about 30 Level 8 profiles beside their Level 6 parents, and have them read before building all Level 8 basins.
