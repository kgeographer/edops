# whgm WO-03 results: alpha-ready profile route

2 Dec 2026. Spec `whgm_wo03_alpha-ready.md`; one-page summary `whgm_wo03_summary.md`. Branch `whgmodal`: `f8a272a` (name-free text), `d323b24` (live rivers), `48674e2` (`sources`), `a0f6b0d` (public URL), and the commit that holds the smoke tests and these files. Local only: **not merged into `v1`, not deployed, nothing pushed**; the merge and the full suite follow review of these two files.

## Items 1 to 5

**1. Name-free text.** `profile_templates.md` v24 (nine `.noname` keys) is committed; `profile_templates_v23.md` is kept. The generator accepts a `.noname` key only beside its base line and without `{name}`, and uses it for lines, frames and the template view when there is no `name`. `place` is null in the response. With a name nothing changes. No `.noname` line read wrongly in context.

**2. Rivers.** Every request looks up the rivers of the resolved point (`wo07_rivers.point_row`). `EDOPS_PROFILE_RIVERS` (default on) switches the sentences off; a failed lookup is logged and leaves them out. The 977 Wikidata labels are tracked (`documentation/EDOPS_river_labels.csv`; `.gitignore` excludes any `data/` folder). The stopgap and `sample_table` are removed. The nine sample places with a basin still match the stored profiles word for word.
- **A flaw of the WO-02 route, fixed:** `units[].text` carried a literal `{name}` for the sentences that open with the place.

Timings, route core in-process with a warm elevation cache (a first pass was confounded by the elevation call and redone), seconds, median / p90 / max:

| set | rivers on | rivers off | river lookup alone |
| --- | --- | --- | --- |
| 50 WO-01 basins | 1.64 / 1.81 / 2.06 | 1.53 / 1.67 / 1.72 | 0.09 / 0.22 / 0.41 |
| 20 real settlements | 1.67 / 1.82 / 1.96 | 1.57 / 1.66 / 1.80 | 0.09 / 0.15 / 0.31 |

| speak rates | S3.1 | S3.3 | OSM credit |
| --- | --- | --- | --- |
| 50 WO-01 basins | 9 unnamed, 41 silent | 1 unnamed, 49 none | 0 of 50 |
| 9 Dashboard examples | 3 named, 1 unnamed, 5 silent | 1 named, 8 none | 3 of 9 |
| 11 random WHG places | 2 unnamed, 9 silent | 11 none | 0 of 11 |

The 20 real settlements are the nine Dashboard examples (hand-picked historical places) and eleven populated places of `gaz.whg_gaz` in md5 order, mostly small villages.

**3. `sources` on the 200.** `sources: {used, not_applied: []}`, each entry with name, version, citation and licence. A source is listed only when it contributed: BasinATLAS always; the elevation service that answered; RESOLVE ecoregions when an ecoregion statement speaks; HydroRIVERS when a river sentence speaks; Natural Earth for a coast statement or a named river; OpenStreetMap and Wikidata only when a river name is shown; OneEarth and Wikipedia when linked (noted "linked only"). Registry entries added: `resolve_ecoregions_2017`, `hydrorivers_v1`, `natural_earth_10m`, `openstreetmap`, `wikidata`, `oneearth`, `wikipedia`.

**4. `links.signature`** takes its host from `EDOPS_PUBLIC_URL` (default `https://edops.computingplace.org`, trailing slash stripped).

**5. Smoke tests** (`tests/test_live_alpha.py`, run by `smoke_alpha.sh`): a profile with and without a name (and its link pointing at this site), a river sentence at Cologne (shows the river tables are there; beyond the WO's list), LBDA at Chaco on `scope=basin`, the 404 with `sources` on both routes. Against a local alpha-mode server: **37 passed, 2 skipped** (the https redirect and the cache header both come from nginx). A local run needs `EDOPS_SITE_MODE=v1alpha EDOPS_PUBLIC_URL=<its own address>` (the file's docstring). Two existing tests changed: the GEDA outside-footprint test now also expects `lbda_v3` (stale since LBDA merged into `v1` on 20 Nov; the deployed alpha predates it), and the cache-header test is skipped on plain http.

## Item 6: deploy list (updates WO-02's); not done

**Disk on the server** (`df -m`, run by Karl): `/` 153,514 MB, 33,646 used, **113,575 MB free** (23% used). The river tables fit with ample room, dump file included.

Database first (additive), then merge, pull, set the setting, restart, purge the nginx `/api/` cache, run `smoke_alpha.sh`.
- `gaz."Ecoregions2017".geom_valid` and its index (`python -m scripts.edop.whgmodal.whgm_build_ecoregion_geom_valid`; table 206 to 413 MB). `ALTER TABLE` needs an exclusive lock and prod 0.4 reads the table: check `pg_stat_activity` for sessions idle in a transaction, set a `lock_timeout`.
- `temporal.lbda_climate` (26 MB): without it every Band T request fails.
- **River tables, now needed by every profile:** `gaz.rivers` (7.7 GB with indexes), `gaz.ne_rivers_10m` (4 MB), `gaz.osm_river_lines` (8 MB). Without them profiles still come back, with no river sentences (logged); the Cologne smoke test catches it.
- `gaz.ne_coastline_10m` (5 MB; coast sentences).
- Verify present: `temporal.geda_climate`, `public.basin06`, `v_basin06_persist_rev2`, `eco_wikitext`, `lu_glc`, `lu_clz`, `Ecoregions2017.oneearth_slug`, and whether `gaz.rivers` is already there (the query in WO-02 results, plus `to_regclass('gaz.rivers')` and `'gaz.ne_rivers_10m'`).
- **Service setting:** `EDOPS_PUBLIC_URL=https://edopsv1a.computingplace.org`. `EDOPS_PROFILE_RIVERS` need not be set (on by default). `EDOPS_CONTACT` is for harvest scripts only.
- Tracked, so they arrive with the pull: templates, `wo05_wikilinks.csv`, `documentation/EDOPS_river_labels.csv`, the registry. `mkdocs build` for the API guide.
- Merge: `whgmodal` into `v1`, with the full suite at that gate (**not run**; last full run 18 Nov: 957 passed, 21 skipped; about 1,100 tests now).

## Tests

Added: `tests/test_whg_noname.py` (4) and, in `tests/test_whg_profile_route.py`, the no-name text, a riverside place, the river setting off, a failing lookup, the 200 `sources` and the signature link's host. Changed: the sample match requires the template version not to be older than the stored record's (23 to 24 by added lines only); `tests/regionality/test_registry.py` lists the seven new ids. Last runs: `-m whg` 73, `-m regionality` 134, profile endpoint, edge cases, page and surface 28, docs and API 27, alpha smoke 37 passed and 2 skipped. `-m lbda` not re-run since WO-02.

## Public API changes, for the v1 release notes (adds to WO-02's list)

1. `/api/profile` without `name` returns name-free text, and `place` is null.
2. `/api/profile` 200 has `sources`.
3. River sentences for any place (setting to switch off).
4. `units[].text` has the place's name filled in.
5. `links.signature` points at the configured site.

## Needs attention

1. Merge and full suite not done: after review of this file and the summary.
2. A silent river lookup does not credit HydroRIVERS although consulted; Natural Earth is credited for the coast sentence even when BasinATLAS's coast flag triggered it.
3. HydroSHEDS and One Earth licence terms are not checked (the registry entries say so).
4. `docsite/data-sources.md` does not list the seven new sources; `/api/signature`'s `meta.data_sources` is unchanged (they are not signature sources).
5. A failed river lookup is only logged: a server missing `gaz.rivers` would give profiles without rivers, not an error.
6. No statement timeout on the river lookup (measured max 0.41 s locally; server not measured).
7. Rivers rarely speak for small places (2 of 11 random WHG places).
8. The OpenStreetMap credit wording is a legal question not settled.
9. From WO-02: a locus (hull) is not handled; Level 8 returns the Level 6 parent; nginx caches responses 6 hours by URL; `name` is user text a caller must escape.
10. The alpha needs `EDOPS_PUBLIC_URL`, or its link test fails.

## Gate

Karl calls the route without a name ("This place…") and with a name for a sample place (word for word), a riverside place outside the samples (a river sentence), the same with rivers off (`EDOPS_PROFILE_RIVERS=off`, restart), and checks `sources`. `smoke_alpha.sh` passes locally.
