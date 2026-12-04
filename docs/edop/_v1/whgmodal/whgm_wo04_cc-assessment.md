# whgm WO-04: CC's assessment, before work starts

4 Dec 2026. On `whgm_wo04_profile-store.md`, for Karl and Opus. No code changed.

## Verdict
The work order aims at the right thing; proceed, with the changes below. In the WO-01 timings (local, 2 Dec, after its fixes) about 1.6 s of a 1.87 s median profile was the two in-process signature calls (`/api/areas` 1.16 s, `/api/signature` 0.42 s including elevation). Basin facts in a table replace them. The other sizeable database cost, the per-basin river query (`OWN_SQL`), is in the list too.

## Suggested changes
1. **Elevation will be what is left.** It is an external call (about 0.3 s locally) that a store cannot remove. Item 1 should time it from the server. From memory, **not verified**: the public OpenTopoData service limits calls per second and per day, which matters with WHG traffic. Worth checking.
2. **The stored river result bakes in a threshold.** "Smallest river order with more than 1 km inside the basin" fixes the 1 km (`OWN_MIN_KM`), so changing it would mean a rebuild. Storing the longest in-basin length for each river order keeps "values, not verdicts".
3. **The gate is circular.** Item 6 measures on the server, but the decision whether the store goes to the alpha comes afterwards. The new tables can be loaded (additive) and timed from a separate copy of the code, leaving the alpha service as it is.

No speed target is proposed: Karl judges the measured figures.

## Worth spelling out in the work order
- **Monthly rainfall and temperature** must be stored: the profile returns them (`monthly` block).
- **The store should reproduce the shape** of what the generator now gets from the two calls (the `fetch` hook of `build_facts`). Wording and rules then stay untouched, and the fallback is the current code.
- **Identical-text check:** add Level 8 requests and a moved point; run with the river time limit off.
- **Level 8 later** is more than a rebuild: the generator has Level 06 written into it in places (`wo04_fill`, `wo06_rings`, `wo10_profiles`).
- **Branch:** `whgmodal` was merged into `v1`, and `v1` is one commit ahead (`01541dd`). Bring `whgmodal` up to `v1` first.
- **Neighbour comparisons** (design question 3): CC would keep deriving them on request from basin facts joined to neighbours; ring building took about 4 ms per basin.

## Suggested order
1. Fix A (river timeout not recognised) and the 2 s limit, separately, as the work order says.
2. Item 1. It can run read-only on the server now, and shows where the time goes before any table is built.
3. Tables built locally, then dumped and loaded to the server, as on 4 Dec.

## Not estimated
Build time and size of the basin facts table. WO-01 estimated only neighbours, flow and ecoregion shares (about 8 minutes one basin at a time, about 16 MB).

## Meanwhile
The alpha stays as deployed (`v1` at `01541dd`), with the bug in Fix A. The note to Stephen waits. Deploy record: `docs/edop/_deploys/whgm_alpha_deploy_results.md`.
