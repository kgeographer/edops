# whgm WO-08 results: serve Level 8 profiles

19 Dec 2026. Spec `whgm_wo08_level8-serve.md`; summary `whgm_wo08_summary.md`. Branch `level8` (`f56c024`), merged back into `v1` by fast-forward, then a test-only commit on `v1`; deploy checklist `docs/edop/_deploys/whgm_level8_alpha_deploy.md`.

## Items

### 1. Level 8 rows into the store

The WO-07 trial store `profile_trial8` (all 190,675 Level 8 basins) was dumped (`pg_dump -Fc`, 124 MB, `output/edop/whgmodal/wo08/profile_l8.dump`), restored as a temporary schema, and its Level 8 rows copied into `profile` in one transaction (`output/edop/whgmodal/wo08/load_l8.sql`); `profile.progress` created from the trial's definition. The trial's `point_elevation` was not copied (saved lookups, not keyed by level; `profile` keeps its own).

| Table | Level 6 | Level 8 |
|---|---|---|
| basin_facts | 16,397 | 190,675 |
| neighbours | 91,298 | 1,113,834 |
| flow | 91,298 | 1,113,834 |
| eco_shares | 31,449 | 257,752 |
| river_lengths | 65,073 | 545,789 |
| build | 5 | 5 |
| progress | — | 953,375 |

- **Local:** the existing `profile_trial8` renamed as a safety copy, the dump restored (31 s), the load (23 s), counts equal to the safety copy, both dropped.
- **Server:** dump copied (67 s, checksums equal), restored (28 s), loaded, the same counts, the temporary schema and the dump removed. Level 6 unchanged at both.

### 2. The route serves Level 8

- `profile_request.build_profile(conn, lat, lon, level=6, name=None)` runs inside `L.at(level)`: the basin profiled is the point's own at the level requested. The Level 6 parent logic and the `profile_level` parameter are gone.
- `to_route_response`: `level_served` is the level requested; `level_note` is gone.
- A Level 8 basin not in the store falls back to live computation (`store_fallback` true), as at Level 6.
- The moved-point distance (`snap_m`) is set from the move at the level served when the facts have not set it.
- Before the deploy, the alpha's `query_log` had three profile calls (17–18 Dec), all Level 6. Karl: WHG will call Level 8, with no name.

### 3. Loci at Level 8

`locus.py`: `SERVED_LEVEL` removed; `_basin_of`, `relations` and the `next_down` query use `L.get()` and `L.q()` and read `{store_now.SCHEMA}.flow`; `other_basins(conn, sel, medoid_hid, level=6)` runs inside `L.at(level)`. The POST route passes `body.level`.

| Fixture | Basin | Used / set aside | Other basins |
|---|---|---|---|
| Koblenz | 2080420340 | 7 / 0 | 2080420240, 4 points, same (same next basin) |
| Khartoum | 1080601190 | 5 / 1 (over 5 km from the medoid) | 1080601200, 2 points, same |
| Porto | 2080019150 | 5 / 0 | none |
| Bangor | 2080050340 | 1 / 0 (two points, one distinct) | none |

The same as WO-07a, locally, in `tests/test_whg_locus.py` and on the alpha (no name).

### 4. Templates v28

- v27 frozen as `app/data/profile/profile_templates_v27.md` (added with `-f`: a `data/` rule in `.gitignore` catches it).
- Water-bodies basins (GLiM class 11, S4.2 "water bodies"): two optional frames in place of "The underlying rock is mostly water bodies." `S4.frame.water`, "Much of the basin is open water, with no rock mapped beneath it.", where HydroLAKES puts 25% or more of the basin under lakes (`OPEN_WATER_LAKE_PCT`); else `S4.frame.nolith`, "No rock type is mapped for most of the basin." `wo04_fill` marks the S4.2 unit `open_water`; both frame choosers (`wo04_fill`, `wo10_profiles.frame_key`) use `s4_frame()`.
- Why the 25% rule (Karl): Level 8 water-bodies basins average 53% lakes and 64% have 25% or more (other basins: 2%), but Alexandria's has 0.6%.

| Level | Water-bodies basins | Open water (≥ 25% lakes) | No rock named |
|---|---|---|---|
| 6 | 144 | 108 | 36 |
| 8 | 1,734 | 1,116 | 618 |

- The catchment ratio (`S3.2a`) has a thousands separator (`f'{r:,.0f}'`): Koblenz at Level 8, "3,204 times". Basins with a ratio of 1,000 or more: 388 at Level 6, 7,504 at Level 8 (an upper bound: the sentence appears only for some water classes).
- Same-text check (WO-07's 17 baseline responses; the date in the citation now masked): the 16 Level 6 cases unchanged apart from the version; Level 8 Tbilisi differs, as expected (now its Level 8 basin).

### 5. Exemplars at both levels

- **Records:** `scripts/edop/whgmodal/whgm_wo08_sample_records.py` rebuilds the samples through `build_profile` at Level 6 (`<slug>.json`) and Level 8 (`<slug>-l8.json`, with `level: 8`), each with its file in `response/`; Koblenz through `whgm_wo06a_koblenz_record.build(level)`. Tristan da Cunha (no basin) keeps its v25 record and has no Level 8 record. `index.json` is unchanged, so the Dashboard's stored-record mode (Level 6) is unaffected. Replaces the `wo10_profiles` notebook for rebuilding the samples.
- The rebuild changed no stored text apart from the version (v25 to v28; Koblenz v27 to v28), except Santa Fe's point elevation, 2,128 m to 2,133 m (the elevation services differ by a few metres).
- **WHG tab of Using EDOPS:** a Level 6 / Level 8 button pair beside "Show template", kept in the address (`level=8`) and by the place pills; the meta line names the level and the basin's area ("Level 8 basin of about 34 km². Template version 28, …"); Level 8 disabled for Tristan da Cunha. Karl checked it in the browser.
- **Examples page** (`/static/profile-examples.html`): "Samples, at Level 6 and Level 8", nine places with a link at each level; Koblenz's stored POST responses at both levels and the `curl` line with `"level"`; the old Level 8 note replaced by "Tbilisi at Level 8".

### 6. Docs and Swagger

The GET `level` parameter, the response fields (`level_served` "the same"; `level_note` gone), the POST `level` field and the POST "What EDOPS does with the points" line in `app/api/routes_dashboard.py`; the "Profiles" note in `scripts/edop/docsite/generate_api_guide.py` ("Pass `level=8` for the smaller Level 8 basin around the place: the basin described and its neighbours change, and so does the text about them; the facts about the point itself … do not."). Median basin areas behind the wording: 5,318 km² (Level 6), 476 km² (Level 8). `docsite/api.md` regenerated; no "parent" left in it or in the schema.

### 7. Deploy

`docs/edop/_deploys/whgm_level8_alpha_deploy.md`, all steps done 19 Dec:
- Full suite before the merge: 1151 passed, 62 skipped (11 min 39 s; the skips are the live-server tests). `level8` merged back into `v1` (`f56c024`, fast-forward), `v1` pushed.
- Server checks, the store load (section C above), pull, docs (3 files changed), restart (workers up in 37 s, no errors), cache purge.
- Verified on the alpha: smoke tests 41 passed (with the new Level 8 test); Tbilisi, Timbuktu and Koblenz at Level 8 by GET, texts identical to local; Koblenz POST at Level 8; WHG's call (Level 8, no name) by GET and POST; the other three fixtures by POST; Swagger and the API guide; Karl's browser check; 0.4 health. Five `query_log` rows from the POSTs (19 Dec, `v1alpha`).

### 8. Khartoum's river (trace only)

- Tier 1 (a class 4+ reach within 25 km, named): the reach is 5.6 km away and the Natural Earth line of the Blue Nile (Q882739) is 0.8 km from it, with no second river within 5 km and the label agreeing; but `gaz.osm_river_lines` has no line for Q882739, so the OpenStreetMap check refuses the name.
- Tier 2 (an unnamed class 5+ reach within 3 km): 5.6 km, too far. So Khartoum's profile says nothing about rivers.
- The wider cause: `gaz.osm_river_lines` holds lines for 115 rivers, those near the 574 research points of `output/edop/whg/wo07_rivers.csv` (`wo08_osm_rivers.qids()`). Natural Earth has 985 rivers with a Wikidata id (967 with labels), so about 850 can never be named.
- What would change it: fetch the Blue Nile's line (Khartoum would read "about 6 km from the Blue Nile", if it passes the 3 km gate); fetch lines for all Natural Earth rivers (a one-time additive load into `gaz`, then a server reload); or raise `NEAR_KM` (only an unnamed mention, and other places change too). None touches the store.

## Tests

- `tests/test_whg_level.py`: Level 8 profiles the Level 8 basin from the store; Level 6 is the default.
- `tests/test_whg_profile_route.py`: Level 8 GET gets its Level 8 basin (no `level_note`); a Level 8 basin not in the store is computed live and says so; the two water-bodies frames (Alexandria; Lake Nasser, basin 1080349680, 62.8% lakes); "3,204 times".
- `tests/test_whg_locus.py`: Level 8 POST for the four fixtures (WO-07a's values, no name).
- `tests/dashboard/test_using_ui.py`: the WHG tab's level switch (Koblenz at Level 8, the address, Tristan).
- `tests/test_live_alpha.py`: a Level 8 profile comes from the Level 8 store.
- `scripts/edop/whgmodal/whgm_wo07_same_text.py`: the citation's date masked.

## Needs attention

- Fetch OpenStreetMap lines for all Natural Earth rivers (about 850 missing): a small work order of its own.
- Alexandria at Level 8: "No rock type is mapped…" beside "Karst outcrop covers up to about 100% of the basin"; maps disagree at that coast.
- Swagger's 200 example for `/api/profile` is `"string"` (no response model), GET and POST.
- The WO-07 and WO-07a check scripts read `profile_trial8` or set `locus.SERVED_LEVEL`, both gone; kept as records.
- `v1` has one commit beyond the alpha (the extended Level 8 POST test); not pushed.
