# whgm WO-07: Level 8 profiles, trial

Draft of 18 Dec 2026. First of two work orders for Level 8 profiles; the full build and serving follow in WO-08, after this gate. Background: WO-04 (`whgm_wo04_results.md`, section "Level 8: not delivered, and why"). Merge and deploy are Karl's.

## Goal

Find out what a Level 8 profile store costs to build and whether the profiles read right at Level 8, before building all 190,675 basins, so the full build runs once.

## Items

1. **The issues, under the board's new convention.** This is the first work order under it: features live as issues in `edop_design`, work as issues in `_edops`, one per work order, linked to its feature. On the board "Environmental Dimensions of Place":
   - a feature issue in `edop_design`, "Level 8 profiles", covering this WO and WO-08, status In progress;
   - a work issue in `_edops` for this WO, linking this file, status In progress, attached to the feature issue as a sub-issue (confirm sub-issues work across the two repos; if not, link them in each issue's text and say so);
   - no milestone;
   - a short note of the convention in `edop_design` (its README or a `board.md`), for Karl to review: what goes in which repo, the status columns, and how a work issue links to its feature.
2. **Level as a parameter.** Pass the level through the generator, the store code and the build script: the files listed in WO-04's "Where Level 06 is written in". Level 6 output must not change (WO-04's same-text check, rerun). Add an index on `hybas_id` to `basin08` (and `basin06` if missing).
3. **Trial build, on both machines.** Build the store for the same 200 or so Level 8 basins, into a schema of its own, on the laptop and on the Hetzner server (from a separate copy of the code, as in WO-04). For each: times per table and per basin, CPU and memory use while it runs, and a projection for all Level 8 basins (time and size). Say what the projections rest on.
   - **Where the full build should run.** Assess the server: its cores, memory and free disk; the build's load on the live 0.4 site and the alpha while it runs (WHG calls both), and how to limit it (low priority, overnight, how many workers); and whether the build can run detached. Assess the laptop: how much of it the build occupies. Recommend one, for Karl to decide.
   - **Resumable.** The full build must be able to stop and resume without starting over (in chunks, recording what is done), wherever it runs. Show this in the trial.
4. **Profiles side by side.** For about 30 places, write the Level 8 profile beside the profile of its Level 6 parent. Places: CC proposes from coordinates already to hand, for Karl to approve before generating. They should cover the ten samples, Koblenz, Porto and Bangor, and basins that are small and coastal, on an island, dry, mountainous, and on a large river. Output as one readable file: for each place, the two texts in full, the two basin areas, and the facts that differ.
5. **Thresholds in absolute units.** List every rule threshold expressed in absolute units (areas, lengths, shares and the like), with what it catches across the 30 places at Level 8 and at Level 6.

## Provisos

- No wording, rule or threshold changes: this WO shows the effects; Karl decides on changes at the gate.
- Nothing served at Level 8 yet; the route still answers Level 8 with the Level 6 parent.
- Store values, not text ("values, not verdicts"), as in WO-04, so a later change to wording or thresholds needs no rebuild. If the trial shows a fact the Level 8 text would need that the store doesn't hold, say so: that is what would force a second full build.
- Keep measuring to what the projection needs.
- List anything else under "Needs attention" in one line each.

## Deliverables and gate

- `whgm_wo07_summary.md`, one page; `whgm_wo07_results.md`; the side-by-side profiles as `whgm_wo07_profiles.md`.
- Tests for the level parameter, and the Level 6 same-text check.

Gate: Karl reads the 30 pairs and the threshold list, and decides any threshold or wording changes and whether to go ahead with the full build (WO-08).
