# whgm WO-03b summary: loose ends before the alpha deploy

3 Dec 2026. Spec `whgm_wo03b_loose-ends.md`; record `whgm_wo03b_results.md`. Branch `whgmodal`. **For review.** Items 1 to 7 are in the safety commit `72bcef5`; later edits and these files are not committed. Not merged, deployed or pushed.

- **Done, all eight items.** One scope per unit, in `explain` too. A river timeout shows as `hydrorivers_v1` in `sources.not_applied` (reason `timeout`) with a 5-minute cache lifetime. The small river tables load at app start. Sample profiles regenerated with templates v25; only the S8 sentence changed in their text. The EDOPS citation replaces the placeholder, its version label and address taken from settings. API guide and data sources page updated. 14 rows added to the deferred register.
- **Beyond the spec.** `timeout` is a new reason code in the source registry module; the API guide generator no longer lists framework objects as parameters; the data sources page gained an "Environmental profile data" group (also naming HydroBASINS and Open-Meteo); three stale `/whgmodal` references reworded.
- **Tests.** `(whg or api or dashboard) and not ui` 543 passed; alpha smoke against a local server 37 passed, 2 skipped. Full suite and browser tests not run.
- **Not yet checked.** The new S8 sentence on `/profiles` and the Dashboard; how the alpha's nginx treats `X-Accel-Expires`.
- **For Opus:** the register is gitignored (rows listed in the results); the data sources text has not been previewed (a docs review comes later).

**Gate.** Karl has seen the forced timeout and the unit scopes. Still to read: Tbilisi's default and `explain=true` responses (`wo03b_json/`), the `/profiles` page and the register rows.
