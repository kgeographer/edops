# whgm WO-06a: locus profile, follow-up

Draft of 16 Dec 2026. Follows WO-06 (`whgm_wo06_summary.md`, `whgm_wo06_results.md`) and Karl's decisions on its "Needs attention" list. On the `loci` branch. Merge and deploy are Karl's.

## Goal

Close every WO-06 item, so that the POST form of `/api/profile` is documented and live on the alpha when the reply goes to Stephen.

## Items

1. **The S8 note for a POST.** When several points are given, S8 reads: "Elevation and distances are measured from the most central of the points given." GET keeps "measured from the point given."
2. **Basins that meet at the place.** When the profiled basin and an other basin both drain directly into the same next basin (`next_down`, as at Koblenz and Khartoum), the locus sentence says so instead of "farther downstream". Offer two or three wordings for Karl to choose; the `same` wording stays for basins whose water meets only farther on.
3. **`explain`.** The locus sentence appears in `units` and `explain` as it does in the text.
4. **Exemplars page.** Add Koblenz as a locus exemplar (the WO-06 body), with its profile, straddle sentence and `explain` output.
5. **Tests.** Add: a used point other than the medoid moved in from offshore (`point_moved` in `points_used`); the live computation of relations when the store has no `flow` rows for the profiled basin (a store missing one basin's rows).
6. **Templates.** Items 1 and 2 go in `profile_templates.md` as v27, with v26 frozen first. The new version shows in `template_version` and the citation.
7. **Docs and Swagger.** Regenerate `docsite/api.md`, build the docs site and copy it to the alpha, and restart Swagger, so both show the POST form. Confirm a POST passes through nginx on the alpha uncached.
8. **Deploy checklist.** Add the steps in item 7, and the database step for any table the branch adds or changes.

## Provisos

- No limit on the number of points in a body for now; that is a question for Stephen.
- No other wording changes; GET responses change only in the template version.
- List anything else under "Needs attention" in one line each.

## Deliverables and gate

- `whgm_wo06a_summary.md`, one page; `whgm_wo06a_results.md`.

Gate: the full test suite passes. Karl chooses the item 2 wording; posts Koblenz and reads the new sentence, the S8 note and the `explain` output; sees Koblenz on the exemplars page; sees the POST form in the docs and Swagger on the alpha; and posts Koblenz to the alpha through nginx.
