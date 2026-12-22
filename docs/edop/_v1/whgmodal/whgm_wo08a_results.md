# whgm WO-08a results: river names for all Natural Earth rivers; a Swagger example

19 to 20 Dec 2026. Spec `whgm_wo08a_river-names.md`; summary `whgm_wo08a_summary.md`. Branch `rivernames`, cut from `v1`. Issue `edops` #4.

## Items

### 1. OpenStreetMap lines for all Natural Earth rivers

- **What was missing:** 870 of the 985 Natural Earth Wikidata ids had no line in `gaz.osm_river_lines` (WO-08 fetched only the rivers near the 574 research points). 742 of the 870 lie within 5 km of a class 1 to 4 HydroRIVERS reach, so pruning to rivers the rules could name would have saved little; all were fetched.
- **Batching:** `scripts/edop/whg/wo08_osm_rivers.py` now asks Overpass for ten rivers per query (`BATCH`), each an exact `rel["wikidata"=…]["waterway"]` lookup, and splits the result by the relations' `wikidata` tag. Measured on the same ten rivers: one query 37.4 s (1.5 MB), one by one 513 s plus pauses; the same number of ways for every river.
- **Other changes to the script:** `qids()` reads `gaz.ne_rivers_10m` (985 ids) instead of the research rivers' table; `build(limit)` writes the same per-river cache file (`output/edop/whg/wo08_osm/<qid>.json`) and skips any already `ok` or `none`; `fetch(qid)` is a batch of one; `load_table` unchanged.
- **The run:** 84 batches, about 70 minutes (log `output/edop/whg/wo08_osm_run.log`); 7 batches (70 rivers) failed after their retries with Overpass 502s and all came through on one rerun (`wo08_osm_run2.log`, 7 batches). Our Overpass rate limit (2 slots) was never reached; the errors were on its side.

| Status | Rivers |
|---|---|
| Line found | 878 |
| No waterway relation with the id | 107 (95 rivers, 12 lake centerlines) |
| All | 985 |

- **Loaded locally** by `load_table` (deletes and reinserts every row from the cache): 878 rows; the 115 earlier rows all present with byte-identical geometry; 25 MB (7.9 MB before). 871 of the 878 have a Wikidata label in `documentation/EDOPS_river_labels.csv`, so the labels do not limit naming.
- **No store rebuild:** S3.1 and S3.3 come from `wo07_rivers.point_row`, called when the profile is written, and that reads the table (`_osm()`, once per process).

### 2. What changes in the text

`scripts/edop/whgmodal/whgm_wo08a_river_changes.py` profiles each place twice through the route, name-free, with the river lines limited to WO-08's 115 (`output/edop/whgmodal/wo08a/osm_before_qids.txt`) and with all 878, and compares S3. Output `output/edop/whgmodal/wo08a/changes.json` (both texts for every place). No rule changed.

| Group | Changed |
|---|---|
| Samples, Levels 6 and 8 (Tristan da Cunha, with no basin, left out) | 0 of 20 |
| Places on large rivers, Level 8 | 3 of 7 |
| WO-06 loci, Level 8 (POST) | 1 of 4 |
| GeoNames cities, Level 8 (a fixed draw of 200) | 24 of 200 |
| All | 28 of 231 |

Changes, removed (−) and added (+) sentences:

- **Khartoum** (GET): + The place is about 7 km from the Blue Nile. (POST, the locus: about 6 km.)
- **Varanasi:** − A river runs about 2 km from the place. + The place is about 4 km from the Ganges.
- **Manaus:** − A river runs about 2 km from the place. − That river is much larger than any river within the basin. + The place is about 2 km from the Rio Negro. + The Rio Negro is much larger than any river within the basin.
- **Umreth (IN):** + The place is about 12 km from the Mahi River.
- **Tambopata (PE):** + The place is about 10 km from the Madre de Dios River.
- **Uvinza (TZ):** − The place is on a river. + The place is on the Malagarasi River.
- **Surrey (CA):** − A much larger river runs about 10 km away. + The place is about 10 km from the Fraser River. + The Fraser River is much larger than any river within the basin.
- **Bawāna (IN):** + The place is about 17 km from the Yamuna.
- **South Ockendon (GB):** + The place is about 5 km from the River Thames.
- **Henderson (US):** − The place is on a river. + The place is on the Ohio River.
- **Bor (SS):** − The place is on a river. + The place is on the White Nile.
- **Tezpur (IN):** + The place is about 3 km from the Brahmaputra River.
- **Puerto Francisco de Orellana (EC):** − The place is on a river. + The place is on the Napo River.
- **Guamo (CO):** − A much larger river runs about 12 km away. + A much larger river, the Magdalena River, runs about 12 km away.
- **Nevinnomyssk (RU):** − The place is on a river. + The place is on the Kuban.
- **Tomares (ES):** − A river runs about 2 km from the place. + The place is about 2 km from the Guadalquivir.
- **Orangevale (US):** + The place is about 24 km from the Sacramento River.
- **Jaswantnagar (IN):** − A much larger river runs about 8 km away. + The place is about 8 km from the Yamuna. + The Yamuna is much larger than any river within the basin.
- **Ourense (ES):** − The place is on a river. + The place is on the Minho River.
- **Kishtwār (IN):** − A river runs about 2 km from the place. + The place is about 2 km from the Chenab River.
- **Suchiapa (MX):** − The place is on a river. + The place is about 12 km from the Grijalva River.
- **Pulwama (IN):** + The place is about 9 km from the Jhelum River.
- **Fort Thomas (US):** − The place is on a river. + The place is on the Ohio River.
- **Fleury-les-Aubrais (FR):** + The place is about 4 km from the Loire.
- **Tanggu (CN):** − The place is on a river. + The place is on the Hai River.
- **Manthani (IN):** − A river runs about 3 km from the place. − That river is much larger than any river within the basin. + The place is about 3 km from the Godavari River. + The Godavari River is much larger than any river within the basin.
- **Evesham (GB):** − The place is on a river. + The place is about 18 km from the River Severn.

Readings:

- Most changes name a river the text described generically, or add a named river within the 25 km limit where there was no river sentence (10 places, 3 to 24 km).
- **Evesham and Suchiapa** lose a true "on a river" (Evesham is on the Avon) to a named river 18 and 12 km away. Under the existing rules a nameable large river within 25 km takes precedence over an unnamed nearby one; with 115 names that rarely arose. A naming-rule question, out of scope here (the WO allows no rule change).

### 3. Exemplar records

Not rebuilt: no sample profile's text changes (item 2), and neither do Tbilisi's or Koblenz's, so the Swagger examples stand.

### 4. Swagger example

`scripts/edop/whgmodal/whgm_wo08a_swagger_examples.py` writes two real responses through the app, name-free at Level 8 as WHG calls it: GET Tbilisi (basin 2080616700) and POST Koblenz's seven points (2080420340, with `locus`), about 7 KB each, to `app/data/profile/examples/` (force-added: the `data/` rule in `.gitignore` catches it). `routes_dashboard.py` loads them at import as the 200 examples of GET and POST `/api/profile`, each with a one-line label. Commit `6f761ff`.

### 5. Deploy checklist

Not written; waits until this goes to the alpha. It would hold: dump `gaz.osm_river_lines` (25 MB) and restore it on the server (the table replaced in one transaction), pull, restart (the app reads the table once per process), purge the nginx cache (cached profiles keep their river text for 6 hours), then Khartoum, one other newly named place and Swagger.

## Tests

- `tests/test_whg_profile_route.py`: Khartoum at Level 8 names the Blue Nile (needs the table as loaded here); the Swagger examples are present, name-free at Level 8, and still match the route's template version and sections.
- The 161 WHG-marked tests pass with the new table.

## Needs attention

- **Naming rule:** Evesham and Suchiapa (item 2), a named river farther away replacing a true sentence about the nearby one.
- 107 Natural Earth rivers have no line; looking for ways tagged with the id, not only relations, might find some, but would change how lines are found.
- The deploy checklist (item 5), when this goes to the alpha.
- The full suite, before the merge into `v1`.
