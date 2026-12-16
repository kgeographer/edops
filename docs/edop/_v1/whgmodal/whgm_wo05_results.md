# whgm WO-05 results: where tight loci fall among basins

16 Dec 2026, branch `loci`. Script `scripts/edop/whgmodal/whgm_wo05_loci.py` (local database; CSVs in `output/edop/whgmodal/wo05/`, gitignored). Maps in `wo05_maps/`.

Method. Each member is resolved with `engine.resolve_point`, the function the routes use. It tests whether the basin contains the point and, if none does, moves the point in from up to 5 km. No member needed moving at either level. "km to edge" is the distance to the member's own basin boundary. In every row it equals the distance to the nearest other basin, so the nearest edge is always a watershed line shared with a neighbour, never the coast. The hull is the members' convex hull (`ST_ConvexHull`), resolved with `engine.resolve_polygon`, the resolver behind `/api/signature?scope=area`. Its shares are overlap ÷ hull area.

Level 8 basins in these loci are 34 to 2,002 km² and their Level 6 parents 11,600 to 28,200 km². Matching ID endings (2060019150, 2080019150) are HydroBASINS numbering; the polygons differ.

## 1. Basin per member

| Locus | Member | Type | L6 basin | km to edge | L8 basin | km to edge |
|---|---|---|---|---:|---|---:|
| porto | wd:Q36433 | Q13217644 | 2060019150 | 1.49 | 2080019150 | 1.49 |
| porto | osm:n2986300166 | place=city | 2060019150 | 1.46 | 2080019150 | 1.46 |
| porto | ohm:n2108276797 | place=city | 2060019150 | 1.92 | 2080019150 | 1.92 |
| porto | gn:6458924 | A.ADM2 | 2060019150 | 0.91 | 2080019150 | 0.91 |
| porto | gn:2735943 | P.PPLA | 2060019150 | 1.66 | 2080019150 | 1.66 |
| hamburg | wd:Q1055 | Q1221156 | 2060024170 | 1.98 | 2080024170 | 1.98 |
| hamburg | gn:2911297 | A.ADM1 | 2060024170 | 6.17 | 2080024170 | 6.17 |
| hamburg | osm:n20833623 | place=city | 2060024170 | 5.63 | 2080024170 | 5.63 |
| hamburg | ohm:r2857112 | place=city | 2060024170 | 1.98 | 2080024170 | 1.98 |
| hamburg | ohm:r2857111 | place=city | 2060024170 | 1.98 | 2080024170 | 1.98 |
| hamburg | ohm:r2692829 | place=city | 2060024170 | 1.98 | 2080024170 | 1.98 |
| hamburg | ohm:n2118103724 | place=country | 2060024170 | 5.11 | 2080024170 | 5.11 |
| hamburg | ohm:n2118103723 | place=state | 2060024170 | 5.10 | 2080024170 | 5.10 |
| hamburg | gn:2911298 | P.PPLA | 2060024170 | 5.08 | 2080024170 | 5.08 |
| hamburg | osm:r62782 | boundary=administrative | 2060024170 | 1.98 | 2080024170 | 1.98 |
| hamburg | tgn:8721841 | getty-tgn:300008347 | 2060024170 | 5.72 | 2080024170 | 5.72 |
| pittsburgh | wd:Q1342 | Q21010817 | 7060529460 | 0.01 | 7080529460 | 0.01 |
| pittsburgh | tgn:7013927 | getty-tgn:300008347 | 7060529460 | 0.96 | 7080529460 | 0.96 |
| pittsburgh | osm:n34184938 | place=city | 7060529460 | 0.11 | 7080529460 | 0.11 |
| pittsburgh | gn:5206379 | P.PPLA2 | 7060529460 | 0.13 | 7080529460 | 0.13 |
| pittsburgh | whg:1358:13 | (none in fixture) | 7060529460 | 0.22 | 7080529460 | 0.22 |
| pittsburgh | osm:r188553 | boundary=administrative | 7060529460 | 1.23 | 7080529460 | 1.23 |
| pittsburgh | ohm:n2093450344 | place=city | 7060529460 | 0.03 | 7080529460 | 0.03 |
| koblenz | wd:Q3104 | Q1549591 | 2060420240 | 0.09 | 2080420240 | 0.09 |
| koblenz | gn:2886946 | P.PPLA3 | 2060420240 | 0.61 | 2080420240 | 0.61 |
| koblenz | osm:r62512 | boundary=administrative | 2060420340 | 0.14 | 2080420340 | 0.14 |
| koblenz | osm:n240102654 | place=city | 2060420340 | 0.13 | 2080420340 | 0.13 |
| koblenz | ohm:n2093449559 | place=city | 2060420240 | 0.13 | 2080420240 | 0.13 |
| koblenz | pl:108903 | settlement | 2060420340 | 0.15 | 2080420340 | 0.15 |
| koblenz | wd:Q2205919 | Q2772772 | 2060420240 | 0.68 | 2080420240 | 0.68 |
| khartoum | wd:Q1963 | Q515 | 1060601200 | 1.66 | 1080601200 | 1.66 |
| khartoum | osm:r3851428 | boundary=administrative | 1060601190 | 1.24 | 1080606030 | 1.24 |
| khartoum | osm:n27565117 | place=city | 1060601190 | 0.62 | 1080601190 | 0.62 |
| khartoum | gn:379252 | P.PPLC | 1060601190 | 1.29 | 1080601190 | 1.08 |
| khartoum | tgn:7001619 | getty-tgn:300008347 | 1060601190 | 1.36 | 1080601190 | 0.87 |
| khartoum | whg:1467:2457 | Settlement | 1060601200 | 0.27 | 1080601200 | 0.27 |
| bangor | whg:81850 | (none in fixture) | 2060049690 | 9.21 | 2080050340 | 9.21 |
| bangor | wd:Q3404531 | (none in fixture) | 2060049690 | 9.21 | 2080050340 | 9.21 |

## 2. Per-locus table

| Locus | Setting | Members (distinct points) | L6 basins: members | L8 basins: members | One basin holds all at | Majority basin | Closest member to an edge |
|---|---|---|---|---|---|---|---|
| porto | Douro mouth | 5 (5) | 2060019150: 5 | 2080019150: 5 | Level 8 | none needed | 0.91 km |
| hamburg | Elbe estuary | 11 (8) | 2060024170: 11 | 2080024170: 11 | Level 8 | none needed | 1.98 km |
| pittsburgh | confluence | 7 (7) | 7060529460: 7 | 7080529460: 7 | Level 8 | none needed | 0.007 km |
| koblenz | confluence | 7 (7) | 2060420240: 4; 2060420340: 3 | 2080420240: 4; 2080420340: 3 | neither | L6 2060420240 (4 of 7); L8 2080420240 (4 of 7) | 0.09 km |
| khartoum | confluence | 6 (6) | 1060601190: 4; 1060601200: 2 | 1080601190: 3; 1080601200: 2; 1080606030: 1 | neither | L6 1060601190 (4 of 6); L8 1080601190 (3 of 6, a plurality) | 0.27 km |
| bangor | control | 2 (1) | 2060049690: 2 | 2080050340: 2 | Level 8 | none needed | 9.21 km |

Spread or straddle, for the two loci that split. The distances are from each member to each basin of its locus.

- **Koblenz.** The two basins meet along a line through the city, and the split is the same at Level 6 and Level 8 because it is one edge. Five of the seven members are within 0.15 km of the other basin; the farthest is wd:Q2205919, at 1.48 km. This is the place straddling the boundary, not the members' spread (2.6 km).
- **Khartoum, Level 6.** The split comes from straddling. The two members in 1060601200 are 0.27 km (whg:1467:2457) and 1.66 km (wd:Q1963) from the majority basin; the four in 1060601190 are 0.62 to 1.36 km from the other.
- **Khartoum, Level 8.** The Level 6 straddle is kept, and spread adds a third basin. Only osm:r3851428, an OSM administrative boundary's representative point 6.7 km south-east of the nearest other member, falls in 1080606030; it is 3.82 km from the majority basin. With it, no basin holds more than half the members.
- **Pittsburgh** does not split, but five of its seven members are within 0.25 km of one neighbour (7060529340 at L6, 7080529340 at L8), wd:Q1342 at 7 m. A slightly different representative point would make it a straddle like Koblenz.

In both split loci, every edge that splits members at Level 6 is also an edge at Level 8: the Level 8 basins nest inside their Level 6 parents. Going from Level 8 to Level 6 reunited no locus here.

## 3. Hull, for contrast

| Locus | Hull | Area km² | L6 basins: share of hull | L8 basins: share of hull |
|---|---|---:|---|---|
| porto | polygon | 0.36 | 2060019150: 1.00 | 2080019150: 1.00 |
| hamburg | polygon | 7.70 | 2060024170: 1.00 | 2080024170: 1.00 |
| pittsburgh | polygon | 0.59 | 7060529460: 1.00 | 7080529460: 1.00 |
| koblenz | polygon | 2.03 | 2060420240: 0.83; 2060420340: 0.17 | 2080420240: 0.83; 2080420340: 0.17 |
| khartoum | polygon | 11.15 | 1060601190: 0.75; 1060601200: 0.25 (sum 0.9997) | 1080601190: 0.55; 1080601200: 0.25; 1080606030: 0.20 (sum 0.9997) |
| bangor | a point | 0 | 2060049690 (touches) | 2080050340 (touches) |

The hull meets exactly the basins the members do, at both levels, in every locus. The weights differ: Koblenz's members split 4 to 3, but its hull splits 83 to 17. A hull with no area (Bangor's two members share one coordinate) has no shares. `/api/signature?scope=area` accepts only POLYGON or MULTIPOLYGON and would answer it with 422. Khartoum's shares sum to 0.9997. The hull minus its basins is empty, so the remainder is area arithmetic, not a gap between basins.

## 4. Maps

Only for the loci that split. They show basins (tinted where they hold members), members labelled by id, the hull (dashed), and HydroRIVERS lines, which are coarse at this scale.

- `wo05_maps/whgm_wo05_koblenz_L6.png`, `wo05_maps/whgm_wo05_koblenz_L8.png`
- `wo05_maps/whgm_wo05_khartoum_L6.png`, `wo05_maps/whgm_wo05_khartoum_L8.png`

## Needs attention

- Two of six loci split, both at confluences, at Level 6 as well as at Level 8. The 5 km move never applied, so this fixture does not exercise it; an offshore member (Buenos Aires, on the Río de la Plata, is a candidate) would.
- The profile does not show a straddle. For Koblenz, the majority basin's Surroundings section counts its neighbours ("one of seven that meet here … It drains into one of them") but does not say that the city also lies in 2060420340. The store has the facts: `profile.neighbours` lists that basin, and `profile.flow` gives `same` (both drain into 2060023010). Showing the straddle needs a new rule and template sentence, and an input `/api/profile` does not take today (the locus's other members or basins).
- The chosen point also changes the point facts: Koblenz's Setting gives 173 m from wd:Q3104 and 73 m from pl:108903.
- "The basin holding most members" can be a plurality (Khartoum L8, 3 of 6) or a tie (none here); the principle needs a tie rule.
- Member counts include duplicates: Hamburg's 11 members are 8 points (three OHM relations share one point). Counting members and counting distinct points can give different majorities.
- Administrative units' representative points are in the clusters (gn ADM1/ADM2, osm boundary relations, ohm place=state/country). One of them alone makes Khartoum's third Level 8 basin.
- A one-point or two-point locus gives a point or a line hull, which `scope=area` refuses (422).
- Fixture: whg:1358:13 (Pittsburgh) has no type, and both Bangor members have type null.
- Buenos Aires is still deferred (fixture caveat).
