# whgm WO-05 summary: where tight loci fall among basins

16 Dec 2026, branch `loci`. Analysis only; no change to routes, templates or the store. Tables in `whgm_wo05_results.md`, maps in `wo05_maps/`, script `scripts/edop/whgmodal/whgm_wo05_loci.py`.

## What was done

The six loci of `whgm_wo05_loci_fixture.json` (38 members) were placed in Level 6 and Level 8 basins with the routes' own point resolver, which includes the 5 km move. Their convex hulls were placed with the area scope's resolver. Maps were drawn for the two loci that split.

## Answer for the gate

| Locus | Result | Why |
|---|---|---|
| Porto | one profile at Level 8 | all 5 members in one basin; nearest edge 0.9 km |
| Hamburg | one profile at Level 8 | all 11 in one basin; nearest edge 2.0 km |
| Pittsburgh | one profile at Level 8 | all 7 in one basin, but five within 0.25 km of the same neighbour, one at 7 m |
| Koblenz | majority rule (4 of 7) | the city straddles a watershed line; same split at Level 6 and Level 8 |
| Khartoum | majority rule (L6 4 of 6; L8 3 of 6, a plurality) | straddle at Level 6; at Level 8 one administrative representative point 6.7 km from the others adds a third basin |
| Bangor | one profile at Level 8 | one point (two members, same coordinate); 9.2 km from an edge |

No locus that splits at Level 8 is reunited at Level 6. In both cases the splitting edge is a Level 6 edge too, so "Level 6 only" did not occur.

## What the numbers show

- Splits came from places sitting on a watershed line (Koblenz, Khartoum L6), and once from a member far from the rest (Khartoum L8). Pittsburgh is a straddle that the representative points happened to miss.
- Within these loci the nearest basin edge is always a shared watershed line, not the coast. No member needed the 5 km move.
- The hull meets the same basins as the members, but weights them differently (Koblenz: members 4 to 3, hull area 83 to 17).
- A locus whose members share one coordinate (Bangor) has a hull with no area, which `scope=area` refuses (422).

## Needs attention

- No member needed the 5 km move, so this fixture does not test it (Buenos Aires would).
- The profile does not show a straddle: Koblenz's Surroundings section counts neighbours but does not name 2060420340, the basin across the city. The store has the facts; showing it needs a new rule, a template sentence, and an input `/api/profile` does not take today (the locus's other members or basins).
- The chosen point also changes the point facts: Koblenz's Setting gives 173 m from wd:Q3104 and 73 m from pl:108903.
- The majority rule needs a plurality and tie rule.
- Majorities change depending on whether members or distinct points are counted (Hamburg has 11 members at 8 points).
- Administrative representative points are in the clusters and can add a basin.
- Point or line hulls get 422 from `scope=area`.
- Fixture types are missing for whg:1358:13 and both Bangor members.
- Buenos Aires is still deferred.
