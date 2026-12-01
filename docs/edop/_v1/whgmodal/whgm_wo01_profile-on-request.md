# whgm WO-01: profile on request, smell test

Draft of 1 Dec 2026. Measure first; build nothing that stays.

## Goal

Find out whether a profile can be generated on request for any Level 6 basin fast enough for WHG's modal, and what that would take. Profiles are not bulk-generated until the facts they draw on are frozen. Until then WHG is served from a route that generates profiles on request, if that can be made fast.

## Background

- WO-01 (dash) timed the generator at about 2 s per sample place. That figure depends on ring, pair and flow tables that exist only for about 310 test basins. Outside them, the ring call costs about 9 s at Level 6, and the ecoregion query averages 1.45 s with a tail of up to 17 s, for want of an index on `hybas_id`. Point elevation is an external call of about 0.4 s.
- WHG calls `/api/signature?scope=basin` at Level 8, with Band T for a record's years, and would call a profile route as a second request when the modal opens.
- `/api/profile` exists, internal, and serves the ten stored samples only.

## Items

1. **As built.** Generate profiles for 50 random Level 6 basins outside the sample set, including some coastal and some large ones. Record time per stage, and say which stages fail or fall back without the sample-only tables (ring values, pairs, flow, river names).
2. **Cheap fixes, each measured.**
   - An index on `hybas_id`, and the ecoregion query with the basin picked first, checked for identical results.
   - Neighbour comparisons from per-basin values (a `basin06_scores` table like `basin08_scores`) rather than ring signature calls.
   - Flow from `next_down` at request time.

   Report the per-request time after each fix, on the same 50 basins.
3. **WHG's other call.** Time `/api/signature?scope=basin` at Levels 6 and 8, with bands A–E alone and with Band T for spans of 100 and 500 years, GEDA included, at five of the 50 basins that GEDA covers.
4. **Tables that don't depend on content.** For neighbours, flow and ecoregion shares, estimate the build time and size for all Level 6 basins from what items 1 and 2 measured. Estimate only; do not build.

## Provisos

- Keep it short. Stop when the profile request is under the target, or when the fixes in item 2 are exhausted. List anything else under "Needs attention" in one line each.
- Target: a whole profile request under 3 s at p90 on the local machine, point lookups included.
- No change to the public API, the templates' wording or the stored samples. Text produced in item 1 must match the generator's output for the same basin. Indexes may stay, as they change no results.
- Local machine only. Say how the local machine is likely to compare with the server.

## Deliverables and gate

- `whgm_wo01_summary.md`, one page. `whgm_wo01_results.md`, with a table of stage times as built and after each fix, and the item 3 timings.
- The timing script, kept in the repo.

Gate: Karl reads the tables and decides whether profiles generated on request can go to Stephen's alpha, or which tables need building first.
