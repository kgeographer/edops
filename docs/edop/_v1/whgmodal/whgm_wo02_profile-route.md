# whgm WO-02: public profile route

Draft of 2 Dec 2026. Build on the `whgmodal` branch.

## Goal

WHG can request a profile for any point on land, alongside its current `/api/signature` call, and parse both itself. We are assuming for now there is no need for a separate `/whgmodal` endpoint. Profiles are generated on request, as WO-01 showed is fast enough. Nothing is stored in bulk.

## Background

- WO-01 got a request-time profile to 2.10 s at p90 on 50 basins outside the samples. It did this with a repaired ecoregion geometry (`geom_valid`) plus `ring_now.py` and `flow_now.py`, but nothing serves that path yet.
- `/api/profile` (internal) serves the ten stored samples; the `/profiles` page and the Dashboard's Profile tab read it.
- WHG calls `/api/signature?scope=basin` at Level 8, with Band T for a record's years. Its adapter builds its modal from the response.

## Items

1. **The route.** Make `/api/profile` public and documented. It takes `lat`, `lon` and `level` (6 or 8), and an optional `name`.
   - It generates the profile at request time, using `geom_valid`, the request-time ring and flow, and in-process engine calls where that is straightforward.
   - For now (an interim arrangement), a Level 8 request gets the profile of its Level 6 parent, with that basin's `hybas_id` and a field saying so.
   - Each unit carries the scope it already records (point or basin); units drawn from neighbouring basins are marked as such. How scale is shown per section is decided later, in template work.
   - Without `name`, the `{name}` slots get a marked placeholder until the name-free wording exists.
   - Moved points and no-basin cases behave as in dash WO-10.
   - The response carries the template version and generation time.
2. **`sources` on the 404.** `/api/signature` and the profile route return a `sources` block with their no-basin 404s.
3. **LBDA on `scope=basin`.** Serve it in Band T as GEDA is served, with the per-year coverage note. Leave `MIN_CELLS_FOR_BAND` as it is.
4. **River units, measured only.** For the WO-01 basins, time a request-time lookup of the close river and the much larger river (S3.1, S3.3) with their names. Say what the OpenStreetMap credit would need. Do not wire it in yet.
5. **The first request after idle** (13–15 s in WO-01). Find the cause with one check and propose a fix. Not a sweep.
6. **Deploy list.** List what the alpha needs before it can serve the route: `geom_valid`, `temporal.lbda_climate`, anything else. Deploying is Karl's and CC's job, as usual.

## Provisos

- Keep it short. List anything else under "Needs attention" in one line each.
- No change to template wording, the stored samples, or what the `/profiles` page and the Dashboard show. For the ten sample places, the route's text must match the stored profiles word for word.
- No bulk generation and no store tables.
- List every change to the public API for the v1 release notes.

## Deliverables and gate

- `whgm_wo02_summary.md`, one page. `whgm_wo02_results.md`, with route timings on the WO-01 basins, the river measurements, the idle finding and the deploy list.
- Tests for the route, the 404 `sources` block and LBDA on `scope=basin`.

Gate: Karl calls the route for a sample place (the text matches), a place outside the samples, a Level 8 request, an offshore point (moved) and open water (a 404 with `sources`). He also checks `scope=basin` with Band T at Chaco, which should return LBDA.
