# whgm WO-06 summary: one profile for a locus

16 Dec 2026, branch `loci`. Tables and texts in `whgm_wo06_results.md`.

## What was built

- **POST `/api/profile`** takes several points for one place (a WHG locus) and returns one profile. GET is unchanged; a body with one point gives the GET's profile plus a `locus` block.
- **The profiled basin is the medoid's.** Duplicates are dropped. Points over 5 km from the medoid are set aside, and of the rest at most the 10 nearest are used. Each set-aside point carries its reason.
- **Other basins are named.** The other points are resolved at Level 6. Any basin other than the medoid's is reported with its point count and its relation from the profile store's `flow` table. One sentence at the end of Surroundings says so (template v26, option 1, Karl's choice): "Some of the points given for the place lie in one of the basins around it, whose water meets this basin's farther downstream."
- **The `locus` block** reports the points received and distinct, the medoid, the points used and set aside, and the other basins.
- **Query logging.** GET and POST profile calls are now logged (E7: none had been). The Dashboard's stored-record mode is not.
- **API guide.** The POST form is documented, including "EDOPS describes the environment of the coordinates it receives; it does not determine which place they represent". The guide generator now lists JSON body fields.
- **Tests.** `tests/test_whg_locus.py` has 24 tests. With the related tests, 142 pass.

## Gate results

| Locus | Profile | Straddle sentence | Set aside |
|---|---|---|---|
| Koblenz | 2060420340 (the Rhine side) | names one basin around it, `same` (4 points) | none |
| Khartoum | 1060601190 | names one basin around it, `same` (2 points) | the OSM boundary point, 7.82 km |
| Porto | 2060019150 | none | none |
| Bangor | 2060049690 | none | none; POST equals GET apart from `locus` |

Local times are 0.24 to 0.46 s per request, with no caching.

## Needs attention

- Koblenz's medoid lies in the basin with fewer points (3 of 7), so the sentence names the basin holding 4.
- Two administrative points are kept within 5 km (Koblenz 1.08 km, Porto 1.47 km). No settlement point is set aside.
- There is no cap on the number of points: ask Stephen how many his recipe can produce.
- `same` means the waters meet somewhere downstream, not that they join at once. The wording says only that.
- Tested only in parts: the live relation fallback, and a moved point other than the medoid.
- S8's "measured from the point given" is unclear for a POST: elevation and distances come from the medoid. A POST variant of S8 is needed.
- `explain` output does not include the locus sentence.
- Deploy: POST through nginx untested; the docs site needs a build and copy, and Swagger a restart.
- The full suite is still to run, at the merge gate.
