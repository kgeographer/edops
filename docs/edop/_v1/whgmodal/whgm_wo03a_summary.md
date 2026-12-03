# whgm WO-03a summary: profile response tidy-up and river time limit

3 Dec 2026. Spec `whgm_wo03a_tidy-and-merge.md`; record `whgm_wo03a_results.md`. Branch `whgmodal`. **For review: nothing is committed.** Item 5 (merge, full suite) was not done: Karl decides merges and deploys as a separate step.

- **Done.** Each section of `/api/profile` has a `scope` (`point`, `basin`, `neighbours`, `note`). `units` now comes only with `explain=true`; S1.2c is `basin` and S8.osm is `note`. The response says `generated_text: true`, `generated_by: "edops-rules"` and carries a `citation` (**placeholder wording**, tagged `[placeholder citation]` in the string).
- **River time limit.** 1 s for the whole lookup (agreed with Karl; the spec said a statement timeout). Past it the river sentences are left out, the timeout is logged and HydroRIVERS is not credited. Setting: `EDOPS_PROFILE_RIVERS_TIMEOUT_MS`.
- **Unchanged.** Pages and stored records; the nine sample places with a basin still match word for word.
- **Readers of `units` in the default response:** no page; only two test files, now updated.
- **Beyond the spec.** The sample-match test now supplies the stored point elevation (the two live elevation services disagree by metres).
- **Tests.** `-m "whg or api"` 396 passed; alpha smoke against a local server 37 passed, 2 skipped. Full suite not run.
- **For Karl and Opus:** the citation wording; section scope is each section's main subject (see results, needs attention 2).

**Gate (not yet run).** Karl reads the default and `explain=true` responses for Tbilisi and a nameless place (`wo03a_json/`), and forces a river timeout (`EDOPS_PROFILE_RIVERS_TIMEOUT_MS=1`) to see a profile without river sentences. The spec's "full suite passes on `v1`" waits for the merge.
