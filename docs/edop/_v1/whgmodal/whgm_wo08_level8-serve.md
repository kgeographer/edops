# whgm WO-08: serve Level 8 profiles

Draft of 19 Dec 2026. Follows WO-07 (trial, full Level 8 store built) and WO-07a (questions before serving). Branch `level8`. Open a work issue in `edops` for this WO, a sub-issue of `edop_design` #9, status In progress; close `edops` #1 (WO-07) and #2 (WO-07a). Merge and deploy are Karl's.

## Goal

`/api/profile` serves Level 8 profiles when Level 8 is asked for, GET and POST, from the stored Level 8 facts, locally and on the alpha.

## Items

1. **Level 8 rows into the store.** Load the Level 8 rows of `profile_trial8` into the existing `profile` schema beside Level 6 (restore into a temporary schema, `INSERT … SELECT`, drop the temporary schema), locally and on the server. Report row counts per table and level on both. Drop `profile_trial8` locally once the rows are in `profile`. The server's `profile` gets the `progress` table.
2. **The route serves Level 8.** A request with `level=8` (GET or POST) gets the profile of its Level 8 basin: `level_served` 8, and no parent-basin note. GET with no level stays Level 6. A Level 8 basin missing from the store falls back to live computation and says so, as at Level 6.
3. **Loci at Level 8.** Pass the level through `locus.py` (`SERVED_LEVEL`, `public.basin06`, `profile.flow`), so a Level 8 POST resolves points, the medoid and the other basins at Level 8. WO-07a's Level 8 results for the four fixtures are the check.
4. **Templates v28** (v27 frozen first):
   - the catchment ratio with a thousands separator ("3,204 times");
   - for basins whose main lithology is GLiM "Water Bodies" (`lit_cl_smj` 11): "Much of the basin is open water, with no rock mapped beneath it."
   No other wording changes.
5. **Exemplars at both levels.** The profile examples page shows each sample at Level 6 and Level 8, Koblenz included, as long as the page layout stays simple; if showing both gets tricky, say how and stop at Level 8 only. Rebuild the snapshots.
6. **Docs and Swagger.** The API guide and the route docstrings: Level 8 is served; the parent-basin behaviour is gone; a sentence on what changes between levels (the basin described, its neighbours). Regenerate `docsite/api.md`, build and copy the docs, restart Swagger.
7. **Deploy checklist.** The store load (item 1) as a step, with the dump file and the commands.
8. **Khartoum's river: trace only.** Khartoum's nearest river reach is 5.6 km from the point, so the profile says nothing about rivers. Say why it is neither named nor mentioned, and what would change it. No change.

## Decided, not to change

- Coastal terminal stays as it is (tested on BasinATLAS's coast flag): at Level 8 some river-mouth and coastal basins (Alexandria, Bangor) don't say "meets the sea at its outlet". Revisit only on feedback.
- A river at a confluence stays unnamed ("is on a river"; Koblenz, Pittsburgh). Naming both rivers needs a second reach lookup and a main-stem rule: a limitation for now, mentioned to Stephen.
- FAO slope class words stay.

## Provisos

- Level 6 text changes only where item 4 changes it: rerun the WO-07 same-text check and list every difference.
- List anything else under "Needs attention" in one line each.

## Deliverables and gate

- `whgm_wo08_summary.md`, one page; `whgm_wo08_results.md`.
- Tests: Level 8 served (GET and POST), Level 6 default, fallback at Level 8, the two template changes. Full suite before the merge into `v1`.

Gate: Karl requests Tbilisi, Timbuktu and Koblenz at Level 8 (GET, and Koblenz as a POST) locally and on the alpha, reads them, and checks the exemplars page and the API guide.
