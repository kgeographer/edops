# whgm WO-08a summary: river names for all Natural Earth rivers; a Swagger example

19 to 20 Dec 2026, branch `rivernames` (cut from `v1`). Issue `edops` #4. Detail in `whgm_wo08a_results.md`. Not deployed.

## Done

- **OpenStreetMap lines for every Natural Earth river with a Wikidata id:** 878 of 985 found, 107 without an OSM waterway relation tagged with their id (95 rivers, 12 lake centerlines). Loaded into the local `gaz.osm_river_lines` (115 rows before, unchanged; 878 now; 25 MB). Profiles can now name 878 rivers instead of 115.
- **The fetch is batched:** ten rivers per Overpass query, each still an exact Wikidata lookup. Ten rivers took 37 s in one query against 513 s one by one, with the same lines. The full run took about 70 minutes; 70 rivers failed in Overpass's bad spells and came through on one rerun.
- **What changes in the text** (item 2), name-free at Level 8 unless stated: 28 of 231 places. None of the 20 sample profiles (Levels 6 and 8); 3 of 7 places on large rivers; 1 of 4 WO-06 loci (Khartoum); 24 of 200 GeoNames cities (12%). Mostly a generic river now named ("on a river" to "on the White Nile"), or a named river where there was none (Khartoum: "The place is about 7 km from the Blue Nile.").
- **Sample records** (item 3): not rebuilt; their text does not change.
- **Swagger** (item 4): real Level 8 responses for `/api/profile`, GET Tbilisi and POST Koblenz, name-free, in place of `"string"`.
- **Tests:** Khartoum names the Blue Nile; the Swagger examples are present and still match the route. The 161 WHG tests pass with the new table.

## Findings

- No store rebuild is needed for new river names: the river sentences are looked up when a profile is written. The app reads the table once per process, so the server needs the table, a restart and a cache purge.
- The Overpass service was unreliable throughout (502s from its own servers; our rate limit was never reached). The fetch's retries and one rerun were enough.
- With 878 names, the existing rule that a nameable river within 25 km takes precedence over an unnamed nearby one now shows: 2 of 200 cities lose a true "on a river".

## Gate

Not yet: Karl reads item 2's changes; on the alpha, Khartoum and one other newly named place, and Swagger. Full suite before the merge into `v1`.

## Needs attention

- **Naming rule:** Evesham ("on a river", the Avon, became "about 18 km from the River Severn") and Suchiapa ("on a river" became "about 12 km from the Grijalva River"): a named river farther away replaces a true sentence about the nearby one.
- Deploy checklist (item 5) not written: waits until this goes to the alpha.
- 107 Natural Earth rivers have no line; mapping them by ways tagged with the id, not relations, would change how lines are found.
