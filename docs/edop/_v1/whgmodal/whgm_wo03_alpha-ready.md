# whgm WO-03: alpha-ready profile route

Draft of 2 Dec 2026. On the `whgmodal` branch, merged into `v1` at the end.

## Goal

The profile route is ready to deploy to the alpha for Stephen to test. It speaks without a name, gives river sentences for any place, lists its sources, and points at the right host. The GUI's profiles, which always have a name, are unchanged.

## Background

- WO-02 made `/api/profile` public. A request without a name shows `[place name]`, rivers exist only for the ten samples (from a stopgap), the 200 response has no `sources` block, and `links.signature` is fixed to the 0.4 host.
- `profile_templates.md` v24 adds nine `.noname` keys beside the lines that use `{name}`. No existing line changed.
- The river lookup measured 0.07 s at the median and 0.21 s at p90 (WO-02, item 4). WO-02's test points were placed inside basins with `ST_PointOnSurface`, which tends to land away from rivers, so they probably understate how often real places get a river sentence.

## Items

1. **Name-free text.** With no `name`, the generator uses the `.noname` key wherever one exists. With a name, nothing changes.
2. **Rivers, wired in behind a setting.**
   - Use the request-time lookup from WO-02, item 4, for every place, with a setting that switches river sentences off without a code change.
   - Retire the stopgap.
   - Track the labels or put them in a table.
   - Time it on the 50 WO-01 basins and on about 20 real WHG settlements, and report how often S3.1 and S3.3 speak for each set.
3. **`sources` on the 200.** The profile lists every source it drew on. Add registry entries for RESOLVE (Dinerstein et al. 2017, the ecoregions), OpenStreetMap, Natural Earth and Wikidata, so the lists are complete.
4. **`links.signature` from a setting,** so the alpha points at itself.
5. **Smoke test.** Add to `smoke_alpha.sh`: a profile with and without a name, LBDA at Chaco on `scope=basin`, and the 404 with `sources`.
6. **Merge and deploy list.**
   - Merge `whgmodal` into `v1` and run the full suite.
   - Update WO-02's deploy list with the river tables (`gaz.rivers` 7.7 GB, `gaz.ne_rivers_10m`, `gaz.osm_river_lines`).
   - Check the server's free disk space for them and report it. No deploy.

## Provisos

- Keep it short. List anything else under "Needs attention" in one line each.
- The GUI is unchanged: with a name, the ten sample places match the stored profiles word for word, and the `/profiles` page and the Dashboard show what they show now.
- No wording changes beyond v24. If a `.noname` line reads wrongly in context, list it and don't change it.
- Deploying is Karl's and CC's job.

## Deliverables and gate

- `whgm_wo03_summary.md`, one page. `whgm_wo03_results.md`, with river timings and speak rates for both sets, the full suite result, the updated deploy list and the disk space.
- Tests for the name-free text, the river setting and the 200 `sources`.

Gate: Karl calls the route without a name (the text reads "This place…") and with a name for a sample place (word for word). He also calls a riverside place outside the samples, which should have a river sentence, then the same place with rivers switched off, which should be silent, and checks the `sources` block. `smoke_alpha.sh` passes locally.
