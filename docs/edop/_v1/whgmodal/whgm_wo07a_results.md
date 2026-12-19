# whgm WO-07a results: Level 8, questions before serving

19 Dec 2026, branch `level8`. Spec `whgm_wo07a_level8-questions.md`; issue `edops` #2 (sub-issue of `edop_design` #9). Checks only: no code, template or store changes.

## 1. Coastal terminal

Worked out when the profile is written, not stored. `wo04_fill.provenance()` reads `coast_flag` and `dist_sink` from the stored signature (`basin_facts.sig`); all 190,675 Level 8 rows hold both. A change to the test goes in `provenance()` alone: no rebuild of either store. Testing distance instead of the flag would also make Level 6 river-mouth basins such as Porto and Hamburg "Coastal terminal"; Karl: acceptable, fix only on feedback, not tracked.

## 2. Koblenz's river

Cause confirmed: `wo07_rivers._name()` gives no name when a Natural Earth line of a different river lies within `NAME_KM` (5 km) of the reach.

| Place | Reach | Nearest line | Second line | Text |
|---|---|---|---|---|
| Koblenz | class 3, 0.5 km, 1,812 m³/s | Rhine, 0.1 km | Moselle, 1.7 km | "is on a river" |
| Pittsburgh | class 4, 0.8 km, 385 m³/s | Monongahela, 0.3 km | Ohio, 0.9 km | "is on a river" |
| Khartoum | class 3, 5.6 km, 1,555 m³/s | Blue Nile, 0.8 km | Nile, 5.3 km | silent |

- Pittsburgh is the same case as Koblenz. Only two lines are kept, so the Allegheny (the third river) is not even seen.
- Khartoum is a different case: the reach is 5.6 km from the point, past `NEAR_KM` (3 km) for the unnamed mention, and it is not named under tier 1 either; the second line (5.3 km) is just outside `NAME_KM`. Not traced further.
- **Naming both at a confluence:** the code already has both names, both Wikidata ids and both distances from the reach (`name`, `name2`, `qid`, `qid2`, `name_km`, `name2_km`), and the reach's discharge. It lacks which of the two the reach belongs to (main stem or tributary) and the second river's own reach and discharge; Natural Earth lines carry neither, so it would need a second reach lookup or the OSM course check (`course_check`) run for both. A third river (Pittsburgh) needs more than two lines kept. River facts are fetched when the profile is written (`_LiveRivers`); none of this touches the store.

## 3. "Water bodies" lithology

BasinATLAS `lit_cl_smj` = 11 (GLiM "Water Bodies"): 144 basins at Level 6 (mean 4,588 km²) and 1,734 at Level 8 (mean 550 km²), 0.9% at each level. All get "The underlying rock is mostly water bodies." Among the 30 places, only Alexandria at Level 8.

## 4. Locus requests at Level 8

`scripts/edop/whgmodal/whgm_wo07a_loci.py` (output `output/edop/whgmodal/wo07a/loci.json`). `locus.py` is Level 6 only: `SERVED_LEVEL`, `public.basin06` and `profile.flow` are written in; the script redirects them for the Level 8 run.

| Fixture | Basin L6 → L8 | Points used / set aside | Other basins (L6 and L8) |
|---|---|---|---|
| Koblenz | 2060420340 → 2080420340 | 7 / 0 | one, 4 points, "same", same next basin |
| Khartoum | 1060601190 → 1080601190 | 5 / 1 | one, 2 points, "same", same next basin |
| Porto | 2060019150 → 2080019150 | 5 / 0 | none |
| Bangor | 2060049690 → 2080050340 | 1 / 0 | none |

The locus result is the same at both levels; Koblenz's 34 km² basin still has a single other basin. The rest of Surroundings changes with the neighbours (Koblenz: "one of seven" to "one of five"; Bangor at Level 8 loses its divides and relief sentences).

Surroundings at Level 8:
- Koblenz: "Koblenz's basin is one of five that meet here. Two of them drain into it. It drains into one of them. Of the five basins that meet here, it has the lowest mean elevation and the least relief. Some of the points given for Koblenz lie in one of the basins around it, whose water joins this basin's in the next basin downstream."
- Khartoum: "Khartoum's basin is one of five that meet here. Two of them drain into it. It drains into one of them. Of the five basins that meet here, it has the steepest slopes and the most runoff. Some of the points given for Khartoum lie in one of the basins around it, whose water joins this basin's in the next basin downstream."
- Porto: "Porto's basin is one of nine that meet here. Four of them drain into it. It drains into none of them."
- Bangor: "Bangor's basin is one of ten that meet here. None of them drains into it. It drains into none of them."

## 5. Getting the Level 8 store to the server

- "The chunked load is not built" was about **building** on the server (the 4.9 GB peak of loading and ranking every basin at once), not about loading a finished store.
- **Dump and restore, laptop:** `pg_dump -Fc` of `profile_trial8`: 124 MB, 11 s. `pg_restore` into a scratch database: 29 s, all 190,675 rows; the client used 4 MB. The server side of a restore is bounded by `maintenance_work_mem` (index builds), not by the data size, so 3 GB free is ample. Server time not measured (no further server tests).
- **What names the schema:** `store_now.SCHEMA` and `whgm_wo04_build_store.SCHEMA` (both `'profile'`), and `locus.relations()` (`profile.flow`, written in). Every store table has a `level` column and every read filters on it, so **Level 8 rows can go into the existing `profile` schema** beside Level 6 instead of renaming `profile_trial8`: restore into a temporary schema, `INSERT … SELECT` into `profile.*`, drop the temporary schema. Then nothing needs renaming.

## Needs attention

- `locus.py` needs the level parameter for WO-08 (`SERVED_LEVEL`, `public.basin06`, `profile.flow`).
- The server's `profile` schema has no `progress` table (added in WO-07); the build script creates it on its next run.
- `profile_trial8`: drop it locally once its rows are in `profile` (or kept as the source of the server copy until then).
- Khartoum's river silence (reach 5.6 km away) is not traced.
