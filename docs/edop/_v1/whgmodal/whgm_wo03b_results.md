# whgm WO-03b results: loose ends before the alpha deploy

3 Dec 2026. Spec `whgm_wo03b_loose-ends.md`; summary `whgm_wo03b_summary.md`. Branch `whgmodal`; local only. Items 1 to 7: safety commit `72bcef5`. The register, the three rewordings, these files and `wo03b_json/` came after it.

## Items

**1. Scopes inside `explain`.** The response's copy of the generator's units carries the corrected scopes: S1.2c `basin`, S8.osm `note`, and also the neighbour units (`neighbours`, where the record says `basin`). Stored records unchanged.

**2. River timeout made visible.** `sources.not_applied` has `hydrorivers_v1` with reason `timeout`; the response sends `X-Accel-Expires: 300` and `Cache-Control: max-age=300`. The nginx block recorded in `MAINTAIN_DEPLOY.md` ignores `Cache-Control`, so the first header is the one that acts there. `timeout` added to the reported reasons in `source_registry.py` (only the profile produces it).

**3. River tables at start.** `wo07_rivers.load_lookup_tables`, called from the app's start when rivers are on: Natural Earth lines, OpenStreetMap lines, labels; 0.13 s locally. A table that cannot be read is logged and the app starts.

**4. Templates v25.** Karl ran `wo10_profiles.ipynb` (Cells 1 and 2). Compared with the committed records: in the text, only the S8.point sentence changed (nine places with a basin); also `generated` (2026-12-03), `template_version` (23 to 25) and `provenance`. No figure moved. Tristan da Cunha: date and version only. The nine places match the route word for word.

**5. Citation.** `EDOPS: Environmental Dimensions of Place Service, v1.0 alpha (2026). Computing Place. https://edops.computingplace.org. Environmental profile generated 2026-12-03, templates v25.` Label from `EDOPS_VERSION_LABEL`, address from `EDOPS_PUBLIC_URL`, year and date from the generation time. So the alpha will cite its own address.

**6. API guide.** Section scope as main subject, the citation, `explain=true`, the timeout behaviour. The generator now skips request and response objects (item 2 had added a stray `response` row).

**7. Data sources page.** Three groups in the intro; a profile paragraph under BasinATLAS naming HydroBASINS; a new group "Environmental profile data" with RESOLVE, HydroRIVERS, Natural Earth, OpenStreetMap, Wikidata, OpenTopoData, Open-Meteo, One Earth and Wikipedia. Platform services unchanged. Docs build (strict) succeeds.

**8. Deferred register.** New section "Profile route (`/api/profile`), used by WHG" in `docs/design/deferred_items_register.md` (gitignored). 14 rows:
1. Licence terms: HydroSHEDS/HydroRIVERS, One Earth, HydroBASINS credit, ODbL columns.
2. OpenStreetMap credit wording.
3. Natural Earth credited when BasinATLAS's coast flag triggered the sentence.
4. HydroRIVERS not credited when no river sentence speaks.
5. Locus requests, Level 6 only, WHG's 50 km threshold.
6. River lookup failures other than timeout are only logged.
7. The time limit covers queries, not Python calculations.
8. Rivers rarely speak for small places.
9. The two elevation services differ by metres.
10. `name` is user text a caller must escape.
11. `response/*.json` sample files lack the route's current shape.
12. Point ecoregion lookup reads raw `geom`.
13. Invalid polygons in `Subrealm2023`/`Realm2023`; two area mismatches.
14. Database sessions left idle in a transaction.

**Also.** `/whgmodal` references reworded in `wo10_profiles.py`, `test_whg_wo10a.py` and one line of `CLAUDE.md`.

## After Opus's review

The data sources page's HYDE heading now says 3.5. The route docstring (and `api.md`) now says: "EDOPS describes the environment of the coordinates or area it receives; it does not determine which place they represent." Public API tests pass.

## Responses

`wo03b_json/tbilisi_default.json` and `tbilisi_explain.json` (these replace the WO-03a samples for review).

## Tests

Added: the same scope in `explain` and `units`; the timeout's `not_applied` entry and headers, and no short lifetime otherwise; tables loaded at start (not with rivers off) and a failing table; the exact citation and its settings. `(whg or api or dashboard) and not ui`: 543 passed. Alpha smoke (local alpha-mode server): 37 passed, 2 skipped (nginx only). Not run: full suite, browser tests.

## Public API changes, for the v1 release notes (adds to WO-02, WO-03, WO-03a)

1. Unit scopes in `explain` agree with `units`.
2. A river timeout appears in `sources.not_applied` (reason `timeout`) with a 5-minute cache lifetime.
3. `citation` has its final wording.
4. S8 reads "Elevation and distances are measured from the point given."

## Needs attention

1. Karl's check of the S8 sentence on `/profiles` and the Dashboard.
2. Confirm on the server that the alpha's nginx does not ignore `X-Accel-Expires`; the 5 minutes cannot be tested locally.
3. Merge, full suite and deploy not done.
4. The data sources page text has not been reviewed. HYDE still reads 3.4 elsewhere in the docs (`index.md`, `api.md`'s introduction, `codebook.md`).
5. `CLAUDE.md` "Current work" does not mention WO-03a or WO-03b.
6. The register is gitignored: its rows exist only on this machine.
