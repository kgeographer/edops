# whgm WO-07a: Level 8, questions before serving

Draft of 19 Dec 2026. Checks only: no changes to code, templates or stores. Answers decide what WO-08 (serve Level 8) contains. Branch `level8`. Open a work issue in `edops` for this WO, a sub-issue of `edop_design` #9, status In progress.

## Questions

1. **Coastal terminal: stored or written on request?** The provenance class ("Coastal terminal", tested on BasinATLAS's coast flag) loses "The basin meets the sea at its outlet" for Alexandria, Bangor and a random coastal point at Level 8. Is the class (or the flag it reads) stored in `basin_facts`, or worked out when the profile is written? If the fix proposed in WO-07 (test the distance to the sea, or "drains to the sea") needs a rebuild of either store, say so, and say how long; if not, say where the change would go.

2. **Koblenz's river.** Koblenz "is on a river" at both levels, unnamed, at the Rhine–Moselle confluence. Confirm the cause from the `explain` output (expected: `_name` in `wo07_rivers` returns no name when a line of a different river lies within `NAME_KM`, so two close rivers read as ambiguous). Check Khartoum and Pittsburgh the same way. Then say what naming both rivers at a confluence would take ("on the Rhine where the Moselle joins it", or similar): what the code has to hand, what it would need, and whether any of it touches the store. No wording.

3. **"The underlying rock is mostly water bodies."** Alexandria at Level 8. How many basins at each level have BasinATLAS's "Water Bodies" as their main lithology, and what the sentence says for them now.

4. **Locus requests at Level 8.** Rerun the WO-06 fixtures (Koblenz, Khartoum, Porto, Bangor) with the profile at Level 8 from `profile_trial8`: for each, the medoid's basin, the other basins named, points set aside, and the Surroundings text. Koblenz's Level 8 basin is 34 km², so more than one other basin may be named.

5. **Getting the Level 8 store to the server.** WO-07 notes "the chunked load is not built". Is that about building on the server (the 4.9 GB peak), or loading? For loading: the dump's size, how long a restore takes, and whether it needs more memory than the server has (3 GB free). Renaming `profile_trial8` as the Level 8 store: what else names the schema.

## Provisos

- No changes; report what's found. Measure only what the questions need.
- List anything else under "Needs attention" in one line each.

## Deliverable and gate

`whgm_wo07a_results.md`, short, one section per question. Gate: Karl reads it, and WO-08 is drafted from the answers.
