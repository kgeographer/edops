# whgm WO-06a results: locus profile, follow-up

16 Dec 2026, branch `loci`. Follows `whgm_wo06_results.md`. Bodies used: `output/edop/whgmodal/wo06/*_body.json` (gitignored), posted to the local server without a name.

## Items

1. **The S8 note for a POST.** A new template line, `S8.point.locus`: "Elevation and distances are measured from the most central of the points given." The generator has a switch for several points (`wo04_fill.locus_points`, modelled on the name-free switch). The POST turns it on when more than one distinct point is given. GET, and a POST whose points are all one, keep `S8.point` ("…from the point given"). Bangor's POST still equals its GET.
2. **Basins that meet at the place.** For each `same` basin, `locus.py` compares its `next_down` with the profiled basin's (`public.basin06`). Each other basin in the `locus` block now carries `same_next_basin`. When it is true, the sentence uses `locus.rel.same_next`: "whose water joins this basin's in the next basin downstream" (option A, Karl's choice). `locus.rel.same` stays for water that meets only farther on.
   - Koblenz: both basins drain into 2060023010.
   - Khartoum: both drain into 1060562830.
3. **`explain`.** The locus sentence appears as unit `S6.locus` (scope `neighbours`) in four places:
   - `units`, straight after S6's last unit;
   - `explain.units`, with its lines, for example `locus.one.noname` with the part `locus.rel.same_next`, and its slot values;
   - `explain.template`, as S6's last line;
   - `explain.notes`, for example "S6.locus: 2060420240 (same, same next basin, 4 points)".

   Nothing is added without `explain`.
4. **Exemplars.**
   - **Koblenz is the 11th stored profile** (`app/static/profiles/koblenz.json`, `response/koblenz.json`, `index.json`), so it is a pill in the WHG tab of Using EDOPS. The script is `scripts/edop/whgmodal/whgm_wo06a_koblenz_record.py`: it builds the record as the POST does and adds Koblenz to the index, keeping the other ten.
   - **What the pill shows.** In the text view, the locus sentence and the new S8. In the template view, `locus.one` with `locus.rel.same_next`. The response file also has the `locus` block.
   - **It is a snapshot at v27**, to be rebuilt when the templates change, like the samples.
   - **`profile-examples.html`** has a new heading, "Several points for one place (POST)", linking to the stored response, with a `curl` command for the alpha.
   - **The WHG tab's "How to read a profile"** is rewritten (Karl's choice, option C): it names each section's scale, and the most central point and other basins for a place given by several points.
   - Karl checked the page in the browser.
5. **Tests**, in `tests/test_whg_locus.py`:
   - a used point other than the medoid, moved in from offshore (Pevensey, 2.5 km out), keeps its `point_moved`;
   - with the store's `flow` rows hidden, the live relations equal the store's for all six of Koblenz's neighbours (`dn1`, `other`, `same`, two `up1`, `upN`), and `none` for a basin that is not a neighbour.
6. **Templates.** v27, with v26 kept as `profile_templates_v26.md`. Every profile's `template_version` and citation now say 27 (Karl: no problem for GET).
7. **Docs, Swagger and nginx on the alpha.** Done 17 Dec: `loci` merged back into `v1`, pushed (`b36335d`) and deployed to the alpha by item 8's checklist; no database step.
   - Smoke tests: 40 passed.
   - POST Koblenz over https, twice: 200 (1.08 s, 0.74 s), `hybas_id` 2060420340, v27, the locus sentence and S8; no `X-Cache-Status` on either, so POST is not cached.
   - GET Tbilisi (`src=ui_aux`): `MISS` then `HIT`, v27, text identical to local; WHG's GET calls keep working.
   - `query_log`: the two POSTs logged (ids 155, 156, `site = 'v1alpha'`; kept as test rows). A logged GET was not tried on the alpha.
   - Swagger (`/openapi.json`) lists get and post for `/api/profile`; `/docs/api/` has the POST section.
   - Karl checked the WHG tab and the examples page in the browser; 0.4 is unaffected (`signature_version` 0.4).
8. **Deploy checklist.** `docs/edop/_deploys/whgm_loci_alpha_deploy.md` (ignored by git, like the 4 Dec checklist):
   - merge and push;
   - read-only server checks, including `pyproj` in the alpha's environment and that nginx does not cache POST;
   - pull, the docs build and copy, restart, cache purge;
   - verification over https: POST Koblenz twice, not a cache hit; WHG's GET still working; the query-log rows; the POST in Swagger and the docs; the browser.

   **No database step.** No table is added or changed. `requirements.txt` is unchanged (`pyproj` was already pinned).

## The fixtures after WO-06a

| Locus | End of Surroundings | S8 ends | `same_next_basin` |
|---|---|---|---|
| Koblenz | "…whose water joins this basin's in the next basin downstream." | "…the most central of the points given." | true (2060420240) |
| Khartoum | as Koblenz | as Koblenz | true (1060601200) |
| Porto | no locus sentence (one basin) | "…the most central of the points given." | none |
| Bangor (one distinct point) | no locus sentence | "…the point given." (as GET) | none |

## Tests

- `tests/test_whg_locus.py`: 30 tests.
- Updated for Koblenz as the 11th sample:
  - `test_profiles_page.py` (11 places);
  - `dashboard/test_profile_endpoint.py` (10 stored basins);
  - `dashboard/test_using_ui.py` (11 pills; renamed `test_the_whg_tab_lists_the_sample_places`);
  - `test_whg_profile_route.py`: the word-for-word GET comparison skips records with a `locus` block, deliberately.
- **Full suite, two runs.** Each had 1139 passed, 61 skipped (the live-server tests) and one failure, a different one each time:
  - Run 1: `dashboard/test_using_ui.py::test_the_whg_tab_lists_the_ten_sample_places` (11 pills against 10), caused by this work. Fixed (11, renamed); the file passes (10 tests).
  - Run 2: `dashboard/test_handoff_ui.py::test_the_signature_tab_shows_a_spinner_while_a_run_is_in_progress`, a Playwright timeout: the 30 s wait for the Signature tab's spinner ran out. It is unrelated to this work (a polity on the Dashboard). It passed three times out of three alone (about 17 s each), so it fails only under the suite's load. The wait is now 60 s, like the test's other waits, with a comment.
  - A third run was stopped (Karl): the two fixes touch only their own tests and were re-checked on their own. A full run is due at the merge into `v1`.

## Needs attention

- The spinner test's cause (load) is a reading, not proven. If it fails again, save a Playwright trace and screenshot on failure, so it shows where the page stood.
- The Koblenz record is a snapshot: rebuild it with `whgm_wo06a_koblenz_record.py` whenever the templates change.
- Koblenz is now also a stored basin (2060420340) for the Dashboard's stored-record mode (`/api/profile?hybas_id=`).
- The point limit for a POST body is still Stephen's to give (WO-06).
