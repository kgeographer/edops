# whgm WO-02 results: the public profile route

2 Dec 2026. Spec `whgm_wo02_profile-route.md`; one-page summary `whgm_wo02_summary.md`. Branch `whgmodal`: `6432fe0` (generation core), `7d5916f` (route), `778255b` (404 `sources`, LBDA), `1c080ff` (rivers measured), `26f1a7c` (first request), and the route timing script. Local machine only; nothing deployed; `whgmodal` is not merged into `v1`.

## Item 1: the route

`GET /api/profile?lat&lon[&level=6|8][&name][&explain=true]`, public and documented (Swagger, API guide). It resolves the point at the requested level, takes the Level 6 basin, builds neighbours, ring values and flow from the database (`ring_now.py`, `flow_now.py` from WO-01), fetches the signature and single-basin values in-process (the route functions themselves), and runs the generator unchanged. Code: `scripts/edop/whg/profile_request.py`; `build_facts` takes an optional `fetch` hook (default still the local HTTP calls) and now sets `snap_m` from `point_moved`.
- **Response** (lean, per Karl): `sections` (`text`, `runs`), `units` (id, scope `point`/`basin`/`neighbours`, text), `monthly`, `links`, `hybas_id`, `level_requested`, `level_served`, `name_given`, `template_version`, `generated`; `level_note` on a Level 8 request; `point_moved` when moved; `explain=true` adds the generator's working (template segments, unit traces, notes, provenance).
- **Level 8** gets the Level 6 parent's profile, with its `hybas_id` and a note. **No `name`**: the text carries `[place name]`. **Moved points** (within 5 km of a basin) and **no-basin** cases behave as in dash WO-10. 404 body: `detail`, `reason`, `nearest_basin_km`, `sources`.
- **The pages are unchanged:** with `hybas_id` the route returns the stored record exactly as before; that parameter is hidden from the public schema.
- **River sentences** come from a tracked stopgap (`app/static/profiles/river_stopgap/`, the ten places' rows and the 14 labels they name; README says retire). A place outside the ten has none.
- **Acceptance:** the nine sample places with a basin match the stored profiles word for word (sections and units) with the saved river files under `output/` made unavailable; Tristan da Cunha is a 404 (`no_basin_nearby`), as stored.

## Items 2 and 3

- **`sources` on the 404:** `/api/signature` and `/api/profile` return `sources: {used: [BasinATLAS], not_applied: []}`. Done in the shared handler, so every route's no-basin 404 has it.
- **LBDA on `scope=basin`:** `signature_bands.T.lbda_pmdi` (flat mode: `temporal.lbda_pmdi`), shaped like GEDA's: status, `n_cells`, `coverage` (final year), mean, min, max, series of year, `pmdi`, p10, p90, `instrumental` from 1900. `sources` gains `lbda_v3` (used with `years` when clipped and the early-gap note, or `not_applied`). Values equal the engine's single-basin rows (Chaco Canyon, 11 years). `MIN_CELLS_FOR_BAND` unchanged. New engine entry point `band_t_lbda_for_point`.

## Public API changes, for the v1 release notes

1. `GET /api/profile` is new and public.
2. `GET /api/signature?scope=basin` with Band T: new `lbda_pmdi` block; `sources` gains `lbda_v3`.
3. No-basin 404 bodies gain `sources`.
4. API guide: new profile section and example, 404 note, contact line replaced by a link to GitHub issues.

## Route timings

Through the local `--reload` server (waited until quiet), `name` given, response sizes small (median 7 KB, max 9 KB). Seconds.

| set | n | median | p90 | max |
| --- | --- | --- | --- | --- |
| 50 WO-01 basins, Level 6 | 50 | 1.88 | 1.99 | 2.30 |
| 5 of them, Level 8 (parent profile) | 5 | 1.57 | 1.63 | 1.66 |
| ten sample places | 9 (+ Tristan 404, 0.03) | 1.82 | 1.99 | 2.01 |

WO-01 measured the generator at p90 2.10 s on the same basins; the route is of the same order, with the in-process calls. Each request makes a fresh elevation call (about 0.3 s, cached per worker afterwards). The server was not measured.

## Item 4: river lookup, measured only

`wo07_rivers.point_row` at request time, 50 WO-01 basins: 0.07 s median, 0.21 s p90, 0.38 s max (HydroRIVERS reach queries dominate the tail; name search from memory). One-time loads per worker: Natural Earth lines and index 0.17 s and about 33 MB; OpenStreetMap lines 0.03 s and about 13 MB; labels 0.002 s. For the ten sample places it reproduces the saved rows (10 of 10) and the stored S3.1 and S3.3 text (10 of 10). On the 50 basins S3.1 is silent for 41 and unnamed for 9 (none named); S3.3 silent for 49 and unnamed for 1; the OpenStreetMap credit shows for none (3 of the 10 samples). Wiring it needs: `gaz.rivers` (7.7 GB), `gaz.ne_rivers_10m` and `gaz.osm_river_lines` on the server; the 977 Wikidata labels tracked or in a table (the stopgap holds 14); registry entries for OpenStreetMap, Natural Earth and Wikidata and a `sources` list on the 200; a decision on the credit wording (now "River names contain information from OpenStreetMap, available under the ODbL."). Not measured: the server, or the 7.7 GB table after a long idle.

## Item 5: the 13 to 15 s first request

It is the dev server restarting. `uvicorn --reload` restarts (about 12 s to start) after an edit of a watched file, and a request sent meanwhile waits: a trivial `/api/health` took 10.7 s 1.5 s after a change (spare port). A fresh process's first profile request takes 2.4 s against 2.3 s for the second; a freshly started server's first request 2.4 s. All five outliers in WO-01 and WO-02 followed an edit. No change to the app; a production restart has the same 12 s start (the blue-green cutover covers it). Karl confirmed the server runs with `--reload`.

## Item 6: what the alpha needs

Database first (additive, safe with the code now running), then pull and restart, then purge the nginx `/api/` cache and check.
- `gaz."Ecoregions2017".geom_valid` and its index (`python -m scripts.edop.whgmodal.whgm_build_ecoregion_geom_valid`; 206 to 413 MB; 39 s locally). **Lock caution:** `ALTER TABLE` needs an exclusive lock and prod 0.4 reads the table; check `pg_stat_activity` for sessions idle in a transaction (eight blocked it for 22 minutes locally) and set a `lock_timeout`.
- `temporal.lbda_climate` (26 MB, `pg_dump -Fc -t` and `pg_restore`); without it every Band T request fails, on all scopes.
- `gaz.ne_coastline_10m` (5 MB; each profile queries it for the coast sentences) and `gaz.osm_river_lines` (8 MB; the sample places' river names). Verify present: `temporal.geda_climate` (since 18 Nov), `public.basin06`, `v_basin06_persist_rev2`, `eco_wikitext`, `lu_glc`, `lu_clz`, `Ecoregions2017.oneearth_slug`. To check on the server (psql):

```sql
SELECT t, to_regclass(t) IS NOT NULL AS present FROM (VALUES
 ('temporal.lbda_climate'), ('temporal.geda_climate'), ('gaz.ne_coastline_10m'), ('gaz.osm_river_lines'),
 ('public.eco_wikitext'), ('public.lu_glc'), ('public.lu_clz'), ('public.v_basin06_persist_rev2')) v(t);
SELECT column_name FROM information_schema.columns
 WHERE table_schema='gaz' AND table_name='Ecoregions2017' AND column_name IN ('geom_valid','oneearth_slug');
```

- Not needed yet: `gaz.rivers`, `gaz.ne_rivers_10m`.
- Tracked, so they arrive with the pull: the templates and `wo05_wikilinks.csv` in `docs/design/dashboard/`, the stopgap CSVs, the new modules. Nothing under `output/` is read. No new settings (`EDOPS_CONTACT` is for the harvest scripts only; alpha mode does not intercept `/api/`). `mkdocs build` on the server for the new API guide.
- First: merge `whgmodal` back into `v1` (the alpha deploys from `v1`); the full suite belongs at that gate (last run 18 Nov: 957 passed, 21 skipped; about 1,100 tests now). Add the profile, the Chaco LBDA check and the 404 `sources` to `smoke_alpha.sh`.

## Tests

New: `tests/test_whg_profile_route.py` (19: nine sample places word for word with the saved river files unavailable, Tristan 404, Level 8, moved point, name placeholder, `explain`, unit scopes, input errors, stored-record mode and hidden `hybas_id`, the 404 `sources` on both routes) and `tests/lbda/test_public_basin_lbda.py` (6). Changed: the public-surface test expects `/health`, `/profile`, `/signature`; the test asserting the route was internal is removed (public by design); three exact-list tests in `tests/regionality/test_sources_block_public.py` include `lbda_v3`. Run after the last change: `-m whg` 61, `-m lbda` 46, `-m regionality` 134, dashboard edge cases, profile endpoint and surface 28, docs and API 27, all passed. The full suite was not run.

## Needs attention

1. River sentences exist only for the ten sample places until a live lookup is wired (a follow-up WO); the data and `sources` requirements are in Item 4.
2. The profile 200 has no `sources` block, and OpenStreetMap, Natural Earth and Wikidata are not in the registry or `data_sources` (the lists must be complete).
3. A name-free profile reads "[place name] sits at about…" in its first sentence; nine template lines take `{name}` (Opus and Karl are drafting the wording; for a hull "this area" may be needed).
4. A locus (hull, several basins) is not handled: the route takes one point; the contract with Stephen is open.
5. Level 8 returns the Level 6 parent's profile (interim); a moved point's distance is that of the requested level.
6. `links.signature` in the response is built on the constant `https://edops.computingplace.org`, so on the alpha it points at the 0.4 site.
7. The 404 `sources` is in the shared handler, so internal routes' 404s carry it too; BasinATLAS as "used" on a 404 is my choice.
8. `build_facts` now sets `snap_m` from `point_moved` for HTTP callers too (notebooks).
9. The stopgap CSVs are served publicly under `/static` (harmless); retire them with the live lookup.
10. nginx caches `/api/` responses for 6 hours by URL (name included): a template change needs a cache purge.
11. `name` is user text placed in the response; a caller that renders HTML must escape it (limit 200 characters).
12. Server timings and the first request after a restart (about 12 s) are not measured on the server.
13. From WO-01, still open: `geom_valid` on the server, the unexplained long open transactions, the point-in-ecoregion lookup still on the raw `geom`.

## Gate

Karl calls the route for a sample place (the text matches), a place outside the samples, a Level 8 request, an offshore point (Pevensey Castle: moved) and open water (404 with `sources`), and `scope=basin` with Band T at Chaco Canyon (LBDA).
