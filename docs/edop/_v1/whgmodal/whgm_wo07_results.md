# whgm WO-07 results: Level 8 profiles, trial

18–19 Dec 2026, branch `level8`. Spec `whgm_wo07_level8-trial.md`; summary `whgm_wo07_summary.md`.

## Items

### 1. Issues and indexes

- `edop_design` #9 "Level 8 profiles" (In progress, L); `edops` #1 "whgm WO-07: Level 8 profiles, trial" (In progress, M), a sub-issue of #9.
- Local index `idx_basin08_hybas_id` (`basin06` had one). On the server neither table had one; Karl created both with `CONCURRENTLY`. Single lookup on the server, before and after: `basin06` about 9 ms to 0.13 ms, `basin08` about 200 ms to 0.19 ms.
- Same-text baseline: `scripts/edop/whgmodal/whgm_wo07_same_text.py --save` stores 17 `explain=true` responses (10 stored places, 4 POSTs, Tbilisi at Level 8, offshore Pevensey, open water) in `output/edop/whgmodal/wo07/baseline/`; `generated` and `provenance` are ignored.

### 2. Level as a parameter (`5b7e238`)

- `scripts/edop/whg/level.py`: `LEVELS = (6, 8)`, a context variable (default 6), `L.q()` rewrites `basin06` and `v_basin06_persist_rev2` to the level's table and view, `L.at(n)` sets it for a block and refuses other levels.
- Applied in `wo04_fill`, `wo06_rings`, `wo07_classes`, `wo07_rivers`, `wo08_units`, `wo09_patch_ring`, `wo10_profiles`, `ring_now`, `flow_now` (topology per level), `profile_request` and `store_now`.
- `build_profile(..., profile_level=6)`: 8 only for this trial; the route never sets it.
- Same-text check after the change: 17 of 17 the same. `tests/test_whg_level.py`, 6 tests.

### 3. Trial build (`ba329d5`)

Build script changes: chunks of 50 basins committed with a `progress` row each; `--resume` skips done basins; `--limit`, `--basins` (a file of ids), `--schema`, `--log` (a sampler of CPU and resident memory for Python and the database backend, every 2 s). `store_now.SCHEMA` names the schema read.

**Trial, 200 basins** (`whgm_wo07_basins.py`: the 30 places' basins, then 9 regions × 5 area quintiles), laptop: 23 s, no failures, about 116 ms per basin (basin_facts 80 ms, eco_shares 23 ms). Resume: stopped at 120, resumed the other 80; the rows were identical to a fresh build.

**Full build, all 190,675 Level 8 basins**, laptop (M5, 18 cores, 48 GB), overnight under `nice` and `caffeinate`:

| Table | Rows | Time | Size |
|---|---|---|---|
| basin_facts | 190,675 | 4 h 0 m | 769 MB |
| neighbours | 1,112,628 | 4 m | 139 MB |
| flow | 1,112,628 | 1 m | 121 MB |
| eco_shares | 257,484 | 1 h 5 m | 38 MB |
| river_lengths | 545,219 | 4 m | 59 MB |
| All | | 5.24 h | 1.43 GB with indexes |

- The projection from the trial was about 6 h and 1–1.4 GB; it rested on the trial's per-basin times and a single process.
- Python peaked at 4.9 GB: loading and ranking all basins at once (34 s). The backend peaked at 449 MB. CPU stayed low (one process; Python about 30% of a core).
- Checks: 190,675 distinct basins in `basin_facts`, the count in `basin08`; 953,375 progress rows (5 × 190,675).
- **Server:** 4 cores, 7 GB (3 GB available), load near 0, 107 GB free disk. The build's 4.9 GB peak does not fit; it would need a chunked load. Karl chose the laptop and no further server tests.

### 4. Profiles side by side

`scripts/edop/whgmodal/whgm_wo07_profiles.py` writes `whgm_wo07_profiles.md` (and `output/edop/whgmodal/wo07/profiles.json`). 30 places (`whgm_wo07_places.py`): the 9 samples, the 6 WO-05 loci at their medoids, Cusco, Iquitos, offshore Pevensey, 7 random points (3 coastal, 2 large, 2 other; profiled without a name), Reykjavík, Irákleion, Palermo, Suva, Lhasa. Hilo has no basin within 5 km and was replaced by Palermo.

- All 60 profiles came from the stores (`profile` at Level 6, `profile_trial8` at Level 8): no fact needed live computation.
- Facts differing per place: 4 to 25. The 5 places whose basin is the same at both levels differ only in the neighbour comparisons (4 to 6 facts), because their neighbours are Level 8 basins.
- Units differing most often: the neighbour comparisons S2.3 (29), S5.2, S6.1a, S6.5 (26 each); climate and area S2.1a, S2.2a, S2.2bc, S8.1a (25).
- No empty slots, stray "None" or zero areas in the Level 8 texts.

### 5. Thresholds in absolute units

`scripts/edop/whgmodal/whgm_wo07_thresholds.py` writes `output/edop/whgmodal/wo07/thresholds.csv` (one row per place and level).

| Threshold | Where | Rule | Level 6 | Level 8 |
|---|---|---|---|---|
| Upstream area < 500 km² | `wo04_fill.provenance` | Provenance Undetermined ("small") | 1 | 2 |
| Distance to sink < 10 km, with the coast flag | `wo04_fill.provenance` | Coastal terminal | 11 | 8 |
| Other ecoregion ≥ 10% of the basin | `wo08_units.OTHER_ECO_SHARE` | S1.4 | 12 | 7 |
| Class 4 river (100 m³/s and up) within 25 km; "on" it within 1.5 km; OSM line within 3 km | `wo07_rivers` `NAMED_LIMITS`, `ON_KM`, `OSM_GATE_KM` | S3.1 tier 1 (named) | 5 | 5 |
| Class 5 river (10 m³/s and up) within 3 km | `wo07_rivers.NEAR_KM` | S3.1 tier 2 (unnamed) | 9 | 9 |
| Reach > 1 km inside the basin; two discharge classes larger | `wo07_rivers` `OWN_MIN_KM`, `STEP` | S3.3 "much larger" | changes in 3 places | |
| Outline within 2 km of the coastline | `wo08_units.COAST_TOUCH_KM` | S7.2 / S7.3 | 13 / 7 | 13 / 7 |

Not in absolute units, listed for completeness: the provenance ratios (precipitation or aridity upstream over local > 1.5; ±10% for uniform), headwater ≤ 1.05, coastal_large > 2, the neighbour minimums (3; 5 for "all but one"), the seasonality cuts (0.15, 0.35, 0.60), the slope and UNEP classes, the soil texture triangle. Measured from the point and so unaffected by level: the 5 km snap and locus limits.

**Changes between levels** (16 places):
- **Coastal terminal lost** (Alexandria, Bangor, random coastal 7060008160): the distance to the sea is 0 at both levels, but BasinATLAS's coast flag (its lumped coastal basins) is 1 at Level 6 and 0 at Level 8. The rule tests the flag first, so these become Catchment-uniform, and Alexandria loses "The basin meets the sea at its outlet". Suva keeps the flag at both levels.
- **Big river's catchment dropped** (Timbuktu 382,644 km² upstream to 588; Iquitos 746,430 to 15,244; Santa Fe, Bangor, Cusco): the Level 8 basin is a side basin. Timbuktu's text at Level 8 says it is 13 km from the Niger, with no inflow, and that the Niger is much larger than any river within the basin.
- **Provenance reclassified by the ratios** (Tbilisi, Hamburg, Pittsburgh, random large 3060238050: Catchment-uniform to Local-dominant): the upstream-to-local ratios cross ±10% in the smaller basin.
- **Fewer S1.4 ecoregion mentions** (12 to 7; Timbuktu and Lhasa gain one): smaller basins span fewer ecoregions.
- **Suva:** its Level 6 basin is a lumped coastal basin of 175,335 km² across islands; at Level 8 it is 357 km² and "small".

## Tests

- `tests/test_whg_level.py` (6): Level 6 default and its SQL unchanged; Level 8 names its own table and view and resets; Level 7 refused; flow topology per level; a Level 8 request still served from its Level 6 parent; `profile_level=8` profiles a `basin08` basin.
- `tests/test_whg_profile_build.py`: the refusal test now refuses Level 7. Store, build and level tests: 26 passed.
- Same-text check: 17 of 17.

## Needs attention

- Coastal terminal: test the distance to the sea (or "drains to the sea"), not the coast flag.
- Catchment ratio with no thousands separator ("3204 times", Koblenz Level 8).
- Slope class words side by side (Tbilisi: "moderately steep (22%)" at Level 6, "strongly sloping (14%)" at Level 8).
- Koblenz's river is not named at either level (Moselle line 0.3 km away).
- `profile_trial8`: drop, or rename as the Level 8 store if WO-08 serves Level 8; the server would need 1.43 GB and the chunked load is not built.
- Rebuilding the Level 8 store takes about 5 h on the laptop.
