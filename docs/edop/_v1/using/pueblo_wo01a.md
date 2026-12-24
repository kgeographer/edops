# pueblo_wo01a: the same study through the public API

**Goal.** Redo wo01 as a notebook any EDOPS user could run: "here's an example of what you could do". wo01 read the database directly, which users can't do.

**Issues.** `edop_design` #23 (Pueblo panel), #38 (companion notebooks).

## 1. Public API only
No database, engine or repo imports. Host set in one place at the top (the v1 alpha for now).

## 2. Places
The wo01 list, all 13, written in the notebook with sources. All eight destinations stay, including those where the water contrast fails.

## 3. Steps
- Get one signature and look at what comes back.
- Get all places at Levels 6 and 8.
- Compare water: local and upstream precipitation, discharge.
- Chart LBDA for 1200–1299 at one origin and one destination.
- Map the basins from the outlines the API returns. It has no river lines: use a basemap or a public river file.

## 4. Both levels
Show Levels 6 and 8 side by side, including where the contrast fails. At Level 6 the Mesa Verde basin has the highest discharge of all (81.5 m³/s), because the San Juan runs through it.

## 5. Tables
Save the results as two tables, one row per place and one row per place and year, as a trial of a download format (see "Dashboard: collect places and download" in `edop_design`).

## 6. Report
What the API couldn't supply, any awkwardness in using it, and differences from wo01's values. Check Pecos's zero discharge at Level 8 against the source.

## Provisos
- Jupyter for now; where to publish is decided later.
- No API or app changes.
- Short plain text between cells, marked as placeholder for Karl. Don't interpret.

## Acceptance
Karl runs it top to bottom in a clean environment with no database, and can follow it.

Deliverables: the notebook, `pueblo_wo01a_results.md` and `pueblo_wo01a_summary.md` in `docs/edop/_v1/using/`.
