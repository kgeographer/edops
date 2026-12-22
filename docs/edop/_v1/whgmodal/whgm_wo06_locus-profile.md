# whgm WO-06: one profile for a locus

Draft of 16 Dec 2026, amended the same day after CC's first reading. Follows WO-05 (`whgm_wo05_summary.md`, `whgm_wo05_results.md`, `whgm_wo05_cc_assessment.md`). Merge and deploy are Karl's.

## Goal

A WHG locus (several points for one place) gets one profile. It describes in full the basin holding the locus's medoid, and names, with their relation, any other basins the locus falls in. Points far from the medoid are set aside and reported. A single point behaves exactly as now.

## Items

1. **POST `/api/profile`.** Accept a JSON body `{"points": [[lon, lat], ...], "level": 6 | 8, "name": optional, "explain": optional}`. GET stays exactly as it is. A body with one point gives the same profile as the GET for that point. Log POST requests in `query_log` like GET ones, with `src=api`.
2. **The medoid.** Drop duplicate points. Of the distinct points, the medoid is the one with the least total geodesic distance to the others; ties go to the first in sorted order (lon, then lat). It is resolved as a single point is now (5 km move included); its basin is the profile's basin, and it supplies the Setting facts.
3. **Points set aside.** Points more than 5 km from the medoid are set aside and not resolved. If more than 10 points remain, keep the 10 nearest the medoid. Both kinds are listed in the response with the reason ("over 5 km from the medoid", "over the 10-point limit").
4. **Other basins.** The remaining points are resolved the same way, at the level actually served (6 while Level 8 profiles come from the Level 6 parent), so the basins named match the basin described. `level_served` is reported as in GET. Each other basin carries its relation to the medoid's basin from the store's `flow` table, passed through as the store has it (same, up1, upN, dn1, dnN, other); a basin not in the medoid basin's `flow` rows gets `none`.
5. **The straddle sentence.** When there are other basins, one sentence in Surroundings names them and their relation. CC offers wording options for the classes the sentence handles, with a plain fallback ("also lies partly in neighbouring basin …") for the rest; Karl chooses. The wording goes in `profile_templates.md` as v26, with v25 frozen first, and then to Ruth and Palak's review with the rest.
6. **Response, additive only.** A `locus` block: points received, points used, points set aside with reasons, the medoid, and the other basins with their relations. Nothing existing changes shape.
7. **API guide.** Document the POST form in the route docstring, with one example body, and regenerate `docsite/api.md`. Say what EDOPS does with the points (medoid, 5 km, 10 points, other basins named), and add: EDOPS describes the environment of the coordinates it receives; it does not determine which place they represent.

## Fixtures

`whgm_wo05_loci_fixture.json` as it stands, unfiltered: administrative points included, as WHG sends them today. Koblenz and Khartoum (straddles), Porto (no straddle), Bangor (one distinct point; must match its GET). Khartoum's OSM boundary point (osm:r3851428) is the test of item 3; with it set aside, no fixture names three basins, and none is expected to.

## Provisos

- No caching for the POST form. Report the time per request for the four fixtures; nothing more.
- No change to signatures, the store, or GET responses. Confirm the app accepts POST from a server-to-server client.
- Report each point's distance to the medoid for the four fixtures. If the 5 km rule sets aside a settlement point or keeps an administrative one, list it under "Needs attention"; don't tune the threshold.
- Buenos Aires is dropped from the fixture plan: the offshore move is already covered for single points (`wo03_json/moved-from-offshore.json`), and the medoid is a single point.
- List anything else under "Needs attention" in one line each.

## Deliverables and gate

- `whgm_wo06_summary.md`, one page; `whgm_wo06_results.md` with the four responses' `locus` blocks and Surroundings texts.
- Tests for items 1 to 4 and the Bangor GET/POST match.

Gate: Karl posts the Koblenz and Khartoum bodies and reads the profile, the straddle sentence and the `locus` block (Khartoum's boundary point set aside); posts Bangor and compares it with the GET.
