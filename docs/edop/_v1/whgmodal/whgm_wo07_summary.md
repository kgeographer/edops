# whgm WO-07 summary: Level 8 profiles, trial

18–19 Dec 2026, branch `level8` (cut from `v1`). Detail in `whgm_wo07_results.md`; the 30 pairs in `whgm_wo07_profiles.md`.

## Done

- **Board:** `edop_design` #9 "Level 8 profiles" (feature); `edops` #1, this work order, a sub-issue of it. The convention is in `edop_design/board.md`.
- **Level as a parameter:** `scripts/edop/whg/level.py` (a context variable; queries keep their Level 6 SQL and go through `L.q()`). Level 6 output unchanged: same-text check 17 of 17. The route still serves Level 8 requests from the Level 6 parent.
- **Build script:** chunked (50 basins) with a `progress` table, `--resume`, `--limit`, `--basins`, `--schema`, `--log` (CPU and memory sampled every 2 s).
- **Indexes on `hybas_id`:** `basin08` locally; `basin06` and `basin08` on the server (Karl). A Level 8 lookup on the server went from about 200 ms to 0.2 ms.
- **Full Level 8 store, laptop:** all 190,675 basins into `profile_trial8` overnight: 5.2 h, no failures, 1.43 GB. Peak memory 4.9 GB (the one-time load and rank).
- **30 profiles side by side** and **thresholds** at both levels (items 4 and 5).

## Not done

- **Server trial** (item 3): the server has 4 cores and 3 GB of free memory, less than the build's 4.9 GB peak. Karl chose to build on the laptop and skip further server tests.

## Findings

- **The store holds everything Level 8 needs:** all 60 profiles came from the stores, none computed live. No second full build is needed on that account.
- **The Level 8 texts read well** and are more local: Tbilisi's basin is 2,273 km² instead of 23,251, warmer and drier, with a catchment above that Level 6 does not have.
- **The coast flag rule breaks at Level 8.** "Coastal terminal" needs BasinATLAS's coast flag, which Level 8 rarely sets: Alexandria, Bangor and one random coastal point lose "The basin meets the sea at its outlet" though their distance to the sea is 0.
- **Level 8 can drop the big river's catchment, correctly:** Timbuktu's Level 8 basin is a side basin 13 km from the Niger ("No other basin drains into this one… The Niger River is much larger than any river within the basin").
- **Rules measured from the point** (rivers, coast outline) catch the same places at both levels; the 10% ecoregion share catches 7 places at Level 8 against 12.

## Gate

Karl reads the 30 pairs and the threshold list; decides wording and threshold changes and whether Level 8 is served (WO-08). Tests: `tests/test_whg_level.py` (6) and the store and build tests, 26 passed; full suite at the merge into `v1`.

## Needs attention

- Coastal terminal: test the distance to the sea, not the coast flag (Karl to decide).
- The catchment ratio has no thousands separator ("3204 times", Koblenz); large ratios are common at Level 8.
- Slope class words can look out of order side by side (Tbilisi: "moderately steep (22%)" at Level 6, "strongly sloping (14%)" at Level 8).
- Koblenz "is on a river" at both levels: the Moselle line is 0.3 km away but not named.
- `profile_trial8`: drop it, or rename it as the Level 8 store (`ALTER SCHEMA`) if WO-08 serves Level 8; loading it to the server needs the full 1.43 GB.
- A full rebuild of the Level 8 store takes about 5 h on the laptop; plan it with any template-independent change to the stored facts.
