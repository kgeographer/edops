# whgm WO-03b: loose ends before the alpha deploy

Draft of 3 Dec 2026. On the `whgmodal` branch. Merge and deploy are Karl's.

## Goal

Every item raised in the WO-03 and WO-03a reviews is either fixed here or recorded in the deferred items register, so nothing slips. After this, the profile route is ready for Karl to merge and deploy.

## Items

1. **Scopes inside `explain`.** Apply the WO-03a unit scope corrections (S1.2c `basin`, S8.osm `note`) to the generator's trace inside `explain` as well, so one response never gives two scopes for a unit.
2. **River timeout made visible.** When the river lookup passes its time limit, list `hydrorivers_v1` in `sources.not_applied` with reason `timeout`, and give that response a cache lifetime of 5 minutes instead of nginx's 6 hours.
3. **River tables loaded at start.** Load the small river tables (Natural Earth lines, OpenStreetMap lines, labels) when the app starts, so no profile request pays for the first load and the time limit covers everything a request does.
4. **Templates v25.** `profile_templates.md` is now v25 (Opus, Karl's wording): `S8.point` reads "Elevation and distances are measured from the point given." Regenerate the stored sample profiles with v25 so the `/profiles` page and the word-for-word check match it. Only S8 should change; list any other difference.
5. **EDOPS citation.** Replace the placeholder with: "EDOPS: Environmental Dimensions of Place Service, v1.0 alpha (2026). Computing Place. https://edops.computingplace.org. Environmental profile generated {date}, templates v{N}."
6. **API guide.** In the route docstring (from which `docsite/api.md` is generated), add: a section's `scope` is its main subject (Setting also gives basin facts; Climate and Land cover include comparisons with neighbouring basins); `explain=true` adds the units and the generator's working; the citation. Regenerate `api.md`.
7. **Data sources page.** Add the seven sources from WO-03 (RESOLVE, HydroRIVERS, Natural Earth, OpenStreetMap, Wikidata, One Earth, Wikipedia) to `docsite/data-sources.md`, saying what each contributes to the profile.
8. **Deferred items register.** Add a row for each of these, with why it is deferred and its trigger:
   - Natural Earth credited for the coast sentence when BasinATLAS's coast flag triggered it (WO-03).
   - Licence terms unchecked: HydroSHEDS/HydroRIVERS, One Earth, and whether any BasinATLAS column EDOPS serves is ODbL (trigger: before terms are stated to WHG).
   - A locus (hull) request is not handled; profiles exist at Level 6 only, a Level 8 request getting its Level 6 parent; WHG's 50 km tight-locus threshold (trigger: WHG's response to the alpha).
   - The point-in-ecoregion lookup still reads the raw `geom`, not `geom_valid` (WO-01).
   - Sessions left idle in a transaction for weeks on the database (WO-01); any table change will hang on them (trigger: every deploy's database step).
   - `Subrealm2023` and `Realm2023` each hold one invalid polygon; two ecoregion polygons disagree with the shapefile's own area (Kinabalu montane alpine meadows, East African montane forests) (WO-01).
   - Rivers rarely speak for small places (WO-03), and S8's OpenStreetMap credit wording is not checked against ODbL.

## Provisos

- Keep it short. List anything else under "Needs attention" in one line each.
- No wording changes beyond v25.
- The GUI otherwise unchanged; with a name, the regenerated sample places match the route word for word.
- List the response changes for the v1 release notes.

## Deliverables and gate

- `whgm_wo03b_summary.md`, one page; `whgm_wo03b_results.md`.
- Tests for items 1 to 3 and 5.

Gate: Karl forces a river timeout and sees HydroRIVERS in `not_applied` with `timeout` and the short cache lifetime; reads Tbilisi's default and `explain=true` responses (one scope per unit, the new citation, the new S8 line); checks the `/profiles` page; and sees the register rows.
