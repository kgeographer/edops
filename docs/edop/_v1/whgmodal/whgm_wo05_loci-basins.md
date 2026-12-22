# whgm WO-05: where tight loci fall among basins

Draft of 12 Dec 2026. Analysis only: no change to routes, templates or the store. Merge and deploy are Karl's.

## Goal

Before we propose to Stephen how a locus gets its signature and profile, find out how often a tight locus falls in more than one basin at Level 6 and at Level 8, and whether such a split comes from the members' spread or from the place itself straddling a boundary.

The working principle being tested: a locus gets one profile, for the smallest basin that holds every member; if no single basin does, the basin holding most members.

## Input

`whgm_wo05_loci_fixture.json`, in this folder: five loci collected from WHG's dev Atlas (Porto, Hamburg, Pittsburgh, Koblenz, Khartoum: estuaries and confluences, chosen because a split is likely there) and Bangor as a control. Buenos Aires is deferred (see the fixture caveats) and can be added later as one more locus. Each member has an id, lon/lat and source type. Spreads run from about 1.5 km (Porto) to 12 km (Khartoum).

## Items

1. **Basin per member.** For every member, the containing Level 6 and Level 8 basin (`hybas_id`), and the distance in km to that basin's boundary.
2. **Per-locus table.** For each locus and each level: the number of distinct basins; members per basin; the smallest level at which one basin holds every member (8, 6, or neither); the majority basin when there is a split.
3. **Hull, for contrast.** The basins at each level that the members' convex hull intersects, with each one's share of the hull area. This is what WHG's present area request covers under its 50 km rule.
4. **One map per split locus.** A small static map (PNG) showing members, hull and the basin boundaries at the level that splits. Only for loci that split; none for loci that don't.

## Provisos

- Keep it small: these six loci only. No sampling beyond them, no threshold sweeps, no timing runs.
- Read the basins from BasinATLAS as EDOPS already holds it; use the same point-in-basin logic the routes use, including the 5 km snap for points just offshore, and report when it applies.
- No recommendation in the results beyond what the numbers show; the proposal to Stephen is drafted here afterwards.
- List anything else under "Needs attention" in one line each.

## Deliverables and gate

- `whgm_wo05_summary.md`, one page; `whgm_wo05_results.md` with the tables; the maps beside them.

Gate: Karl reads the per-locus table and the maps, and can say for each locus whether it would get one profile at Level 8, one at Level 6 only, or needs the majority rule.
