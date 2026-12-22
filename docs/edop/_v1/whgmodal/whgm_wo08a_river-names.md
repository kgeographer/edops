# whgm WO-08a: river names for all Natural Earth rivers; a Swagger example

Draft of 19 Dec 2026. Follows WO-08 ("Needs attention"). Open a work issue in `edops` for this WO, a sub-issue of `edop_design` #9, status In progress; close `edops` #3. CC carries out the merge and deploy steps, with Karl reviewing each as it happens; any step needing sudo is Karl's.

## Goal

Any river in Natural Earth can be named in a profile, not only the 115 near the research points, and Swagger shows what `/api/profile` returns.

## Items

1. **OpenStreetMap lines for all Natural Earth rivers.** Fetch the OSM line for every Natural Earth river with a Wikidata id (985; about 850 missing from `gaz.osm_river_lines`), the way `wo08_osm_rivers.py` fetched the first 115, and add them to `gaz.osm_river_lines`. Additive: no existing row changes. Report how many were found, how many have no OSM line, and the table's size. Keep requests to the OSM service polite (rate-limited, resumable).
2. **What changes in the text.** Rerun the samples (both levels), Koblenz and the WO-06 fixtures, and a handful of other places on large rivers (including Khartoum), and list every change to S3.1 and S3.3, old and new. No change to the naming rules, distances or gates: this item shows what more data does under the rules as they stand.
3. **Exemplar records.** Rebuild them with `whgm_wo08_sample_records.py` (and Koblenz's) if item 2 changes their text.
4. **Swagger example.** A real example response for `/api/profile`, GET and POST (Koblenz at Level 8), in place of `"string"`.
5. **Deploy checklist.** The `gaz.osm_river_lines` load as a step (dump of the new rows or the table, restore on the server).

## Provisos

- No store rebuild: river facts are fetched when the profile is written.
- No change to templates (v28 stays).
- List anything else under "Needs attention" in one line each.

## Deliverables and gate

- `whgm_wo08a_summary.md`, one page; `whgm_wo08a_results.md` with item 2's list of changes.
- Tests: a place whose river is newly nameable (Khartoum, if it passes the gates) and the Swagger example present. Full suite before the merge into `v1`.

Gate: Karl reads item 2's changes; on the alpha, requests Khartoum and one other newly named place, and checks Swagger.
