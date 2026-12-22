# whgm WO-06 results: one profile for a locus

16 Dec 2026, branch `loci`. Code: `scripts/edop/whg/locus.py` (new), `app/api/routes_dashboard.py` (POST `/api/profile`), `app/query_log.py`, `scripts/edop/whg/wo04_fill.py` (one line: the new keys are known), `scripts/edop/docsite/generate_api_guide.py` (JSON bodies). Wording: `docs/design/dashboard/profile_templates.md` v26 (v25 kept as `profile_templates_v25.md`). Tests: `tests/test_whg_locus.py`. Bodies and responses: `output/edop/whgmodal/wo06/` (gitignored).

The fixtures are the WO-05 loci as collected, administrative points included, posted without a name (WHG sends none), level 6.

## Items

1. **POST `/api/profile`.** The JSON body has `points` (each `[lon, lat]`), `level` (6 or 8), `name` and `explain`. Bad bodies get 422: no points, a point out of range, a point that isn't a pair, level 7, or no `points` key. GET is unchanged, apart from `template_version` and the citation, which now say 26.
   - Logging: GET `/api/profile` is now logged by the query-log middleware, with the place name taken from `name`. POST is logged from the route, with the medoid's coordinates and `src=api`. Calls with `hybas_id` (the Dashboard's stored sample records) are not logged. This answers E7 of the alpha checklist: until now, no `/api/profile` call was logged.
2. **The medoid.** Duplicates are dropped and the distinct points sorted by lon, then lat. The medoid is the point with the least total geodesic distance (WGS84, `pyproj.Geod`) to the others, the first in order winning a tie. It is resolved as GET resolves a point.
3. **Points set aside.** Points over 5 km from the medoid are set aside. Of the rest, the 10 nearest the medoid are used. Each set-aside point carries its distance and the reason.
4. **Other basins.** The other used points are resolved at Level 6 with `engine.resolve_point`. A point with no basin within 5 km is set aside with the reason "no basin within 5 km", as Karl agreed. Each other basin carries its relation from `profile.flow`, passed through as the store has it, or `none` when it does not meet the profiled basin.
   - `same` means both basins' downstream chains end in the same basin (`flow_now.classify`). It does not say that they join at once. At Koblenz they do (both `next_down` = 2060023010), but the class does not record it.
5. **The sentence.** This is option 1, Karl's choice, in the new part "A locus" of the templates (v26).
   - It is added at the end of Surroundings, both to `text` and as a last run.
   - The relation clauses are relative clauses so they also read after "one" in a list. So `dn1` reads "which this basin drains into".
   - A basin that does not meet the profiled one is "another basin nearby".
6. **The `locus` block**, on every POST response:
   - `points_received` and `points_distinct`;
   - `medoid` (`lon`, `lat`, `hybas_id`);
   - `points_used` (`lon`, `lat`, `km`, `hybas_id`, and `point_moved` where a point was moved);
   - `points_set_aside` (`lon`, `lat`, `km`, `reason`);
   - `other_basins` (`hybas_id`, `points`, `relation`).
7. **API guide.**
   - The POST docstring covers what EDOPS does with the points, the `locus` block, the relation classes, and a Koblenz example checked against a real response. It includes: "EDOPS describes the environment of the coordinates it receives; it does not determine which place they represent."
   - The generator now lists a JSON body's fields. `docsite/api.md` is regenerated, and the only change is the new POST section.

## The four fixtures

| Locus | Points received (distinct) | Medoid | Profile basin | Used | Set aside | Other basins | Time (3 runs) |
|---|---|---|---|---:|---|---|---|
| Koblenz | 7 (7) | osm:n240102654 | 2060420340 | 7 | none | 2060420240: 4 points, `same` | 0.46, 0.26, 0.28 s |
| Khartoum | 6 (6) | osm:n27565117 | 1060601190 | 5 | osm:r3851428, 7.82 km, over 5 km | 1060601200: 2 points, `same` | 0.33, 0.27, 0.28 s |
| Porto | 5 (5) | wd:Q36433 | 2060019150 | 5 | none | none | 0.32, 0.26, 0.29 s |
| Bangor | 2 (1) | its one point | 2060049690 | 1 | none | none | 0.32, 0.24, 0.26 s |

Times are local (development server, store on), not the alpha.

### Surroundings texts

Koblenz: The basin is one of seven that meet here. Three of them drain into it. It drains into one of them. Of the seven basins that meet here, it has the deepest water table. Some of the points given for the place lie in one of the basins around it, whose water meets this basin's farther downstream.

Khartoum: The basin is one of 12 that meet here. Four of them drain into it. It drains into one of them. The basins across its divides are all higher. Some of the points given for the place lie in one of the basins around it, whose water meets this basin's farther downstream.

Porto: The basin is one of ten that meet here. Three of them drain into it. It drains into none of them. All but one of the basins across its divides are lower.

Bangor: The basin is one of six that meet here. None of them drains into it. It drains into none of them. The basins across its divides all receive less precipitation. Of the six basins that meet here, it has the most relief and the most runoff.

### `locus` blocks

Koblenz:

```json
{"points_received": 7, "points_distinct": 7,
 "medoid": {"lon": 7.594395, "lat": 50.353328, "hybas_id": 2060420340},
 "points_used": [
  {"lon": 7.594395, "lat": 50.353328, "km": 0.0, "hybas_id": 2060420340},
  {"lon": 7.599486, "lat": 50.356728, "km": 0.52, "hybas_id": 2060420340},
  {"lon": 7.595885, "lat": 50.358468, "km": 0.58, "hybas_id": 2060420240},
  {"lon": 7.58401, "lat": 50.346249, "km": 1.08, "hybas_id": 2060420340},
  {"lon": 7.57883, "lat": 50.35357, "km": 1.11, "hybas_id": 2060420240},
  {"lon": 7.576916, "lat": 50.34635, "km": 1.47, "hybas_id": 2060420240},
  {"lon": 7.585528, "lat": 50.368806, "km": 1.83, "hybas_id": 2060420240}],
 "points_set_aside": [],
 "other_basins": [{"hybas_id": 2060420240, "points": 4, "relation": "same"}]}
```

Khartoum:

```json
{"points_received": 6, "points_distinct": 6,
 "medoid": {"lon": 32.534912, "lat": 15.563597, "hybas_id": 1060601190},
 "points_used": [
  {"lon": 32.534912, "lat": 15.563597, "km": 0.0, "hybas_id": 1060601190},
  {"lon": 32.536353, "lat": 15.572527, "km": 1.0, "hybas_id": 1060601200},
  {"lon": 32.53241, "lat": 15.55177, "km": 1.34, "hybas_id": 1060601190},
  {"lon": 32.5333, "lat": 15.55, "km": 1.51, "hybas_id": 1060601190},
  {"lon": 32.52654, "lat": 15.60308, "km": 4.46, "hybas_id": 1060601200}],
 "points_set_aside": [{"lon": 32.573898, "lat": 15.50383, "km": 7.82, "reason": "over 5 km from the medoid"}],
 "other_basins": [{"hybas_id": 1060601200, "points": 2, "relation": "same"}]}
```

Porto:

```json
{"points_received": 5, "points_distinct": 5,
 "medoid": {"lon": -8.610833, "lat": 41.15, "hybas_id": 2060019150},
 "points_used": [
  {"lon": -8.610833, "lat": 41.15, "km": 0.0, "hybas_id": 2060019150},
  {"lon": -8.61035, "lat": 41.150219, "km": 0.05, "hybas_id": 2060019150},
  {"lon": -8.61097, "lat": 41.1485, "km": 0.17, "hybas_id": 2060019150},
  {"lon": -8.613343, "lat": 41.14662, "km": 0.43, "hybas_id": 2060019150},
  {"lon": -8.62672, "lat": 41.15556, "km": 1.47, "hybas_id": 2060019150}],
 "points_set_aside": [], "other_basins": []}
```

Bangor:

```json
{"points_received": 2, "points_distinct": 1,
 "medoid": {"lon": -2.91119, "lat": 53.0035, "hybas_id": 2060049690},
 "points_used": [{"lon": -2.91119, "lat": 53.0035, "km": 0.0, "hybas_id": 2060049690}],
 "points_set_aside": [], "other_basins": []}
```

Bangor's POST equals its GET in every key apart from `locus` (and `generated`, when the two calls fall in different seconds). This is checked by `test_bangor_post_matches_its_get`.

### Each point's distance to the medoid

| Locus | Member | Type | km |
|---|---|---|---:|
| koblenz | osm:n240102654 | place=city | 0.00 (medoid) |
| koblenz | pl:108903 | settlement | 0.52 |
| koblenz | ohm:n2093449559 | place=city | 0.58 |
| koblenz | osm:r62512 | boundary=administrative | 1.08 |
| koblenz | gn:2886946 | P.PPLA3 | 1.11 |
| koblenz | wd:Q3104 | Q1549591 | 1.47 |
| koblenz | wd:Q2205919 | Q2772772 | 1.83 |
| khartoum | osm:n27565117 | place=city | 0.00 (medoid) |
| khartoum | whg:1467:2457 | Settlement | 1.00 |
| khartoum | gn:379252 | P.PPLC | 1.34 |
| khartoum | tgn:7001619 | getty-tgn:300008347 | 1.51 |
| khartoum | wd:Q1963 | Q515 | 4.46 |
| khartoum | osm:r3851428 | boundary=administrative | 7.82 (set aside) |
| porto | wd:Q36433 | Q13217644 | 0.00 (medoid) |
| porto | osm:n2986300166 | place=city | 0.05 |
| porto | gn:2735943 | P.PPLA | 0.17 |
| porto | ohm:n2108276797 | place=city | 0.43 |
| porto | gn:6458924 | A.ADM2 | 1.47 |
| bangor | whg:81850, wd:Q3404531 | (none in fixture) | 0.00 (one point) |

The 5 km rule set aside no settlement point. Khartoum's city point wd:Q1963 is kept at 4.46 km. The rule kept two administrative points: Koblenz's osm:r62512 (1.08 km) and Porto's gn:6458924 (1.47 km).

## Tests

`tests/test_whg_locus.py`: 24 tests, marker `whg`. They cover:
- distinct points, the medoid and ties;
- set aside for distance and for the 10-point limit;
- Koblenz's other basin and relation, a point with no basin, and a basin that does not meet the profiled one;
- the v26 lines and the sentence in its forms;
- the POST responses for all four fixtures, Bangor's POST equal to its GET, Level 8 served from Level 6, and six bad bodies;
- logging of POST, of GET, and not of the stored-record mode.

The point elevation is fixed and log writes are recorded, not written. With the related tests (profile route, name-free text, WO-10, profiles page, public API surface, API examples, Dashboard profile endpoint, site mode, store): 142 passed. The full suite has not been run.

## Needs attention

- At Koblenz the medoid falls in the basin with fewer of the used points (3 of 7). The other basin, the one named in the sentence, holds 4. A majority rule would have profiled the other basin.
- Two administrative points are kept, within 5 km of the medoid: Koblenz osm:r62512 (1.08 km) and Porto gn:6458924 (ADM2, 1.47 km). Neither changes the profiled basin.
- There is no cap on the number of points in a body. The medoid's cost grows with the square of the number, so the limit should follow Stephen's recipe: ask him how many points a locus can have.
- `same` says only that the two basins' water ends in the same basin. The WO's example ("draining side by side into the same basin") says more than the class does, so the sentence says "meets … farther downstream".
- Two paths are tested only in parts: the live computation of relations when the store has no rows for the profiled basin (every Level 6 basin is in the store), and `point_moved` on a used point other than the medoid.
- S8 says "Elevation and distances are measured from the point given." For a POST, several points are given and the elevation (S1) and distances (S3) are measured from the medoid only. A POST variant of S8 is needed, with wording for Karl to choose.
- With `explain=true`, `units` and `explain` do not include the locus sentence: it is added after the generator runs.
- POST from a server-to-server client works locally (urllib, TestClient). Through nginx on the alpha it is untested until deploy; nginx caches only GET and HEAD by default, so POST should pass through uncached.
- Deploy: the docs site needs `mkdocs build` and copying to the alpha, and Swagger a restart. From then on the alpha logs GET and POST profile calls.
- The full test suite is to be run at the merge gate.

## Gate

Bodies for posting are in `output/edop/whgmodal/wo06/` (`koblenz_body.json`, `khartoum_body.json`, `bangor_body.json`). For example:

```
curl -s -X POST localhost:8000/api/profile \
  -H 'Content-Type: application/json' \
  -d @output/edop/whgmodal/wo06/koblenz_body.json
```
