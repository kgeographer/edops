# whgm WO-08b results: keep the near river when a farther one is named; deploy with WO-08a

21 Dec 2026. Spec `whgm_wo08b_river-sentences.md`; summary `whgm_wo08b_summary.md`. Branch `rivernames` (commit `80f9ac9`), merged back into `v1` by fast-forward; deploy checklist `docs/edop/_deploys/whgm_rivernames_alpha_deploy.md`. Issues `edops` #5 and #4 (WO-08a).

## Items

### 1. Both sentences

**Where the two rivers meet.** S3.1 names the nearest reach of class 4 or larger (100 m³/s and up) within 25 km when it passes the naming gates (tier 1), and otherwise mentions the nearest reach of class 5 or larger (10 m³/s and up) within 3 km, unnamed (tier 2). Before WO-08b a named river replaced the tier 2 sentence outright. Of the 231 places, 7 have both, with the unnamed reach nearer:

| Place | Named river (km, class) | Nearer unnamed (km, class) | Named river's OSM line from the nearer reach | Result |
|---|---|---|---|---|
| Nevinnomyssk (RU) | Kuban 1.0, 4 | 0.8, 5 | 0.1 km | named alone (within 1.5 km; and a side channel) |
| Uvinza (TZ) | Malagarasi 1.1, 4 | 0.6, 5 | 1.1 km | named alone (within 1.5 km) |
| Yaroslavl (RU) | Volga 1.6, 3 | 1.4, 5 | 2.8 km | both |
| Varanasi (IN) | Ganges 3.9, 3 | 2.3, 5 | 5.3 km | both |
| Suchiapa (MX) | Grijalva 12.1, 4 | 0.9, 5 | 12.6 km | both |
| Evesham (GB) | Severn 18.0, 4 | 0.3, 5 | 17.7 km | both |
| Vila do Conde (PT) | Douro 24.2, 4 | 0.5, 5 | 23.3 km | both |

**The rule** (`wo07_rivers.fill_river_units`): with a named river and a tier 2 reach that is nearer, not the same reach, and the named river not within `ON_KM` (1.5 km), the OpenStreetMap line of the named river is measured from the nearer reach's closest point; over `SAME_KM` (1.0 km) the two are different rivers and S3.1 uses `S3.1.both_on` (nearer reach within 1.5 km) or `S3.1.both`; otherwise the named river alone, as before. S3.3 counts both reaches as already spoken of. With no `S3.1.both` line in the template the old behaviour holds.

**Same river: how it is decided.** The nearer reach is, by construction, smaller than the named one (class 5 against 4 or larger), so it is nearly always another river (Varanasi's lies 5.3 km from the Ganges' line; probably the Varuna or the Assi, not checked). A side channel of the named river is the exception; Nevinnomyssk's lies 0.1 km from the Kuban's line. On these 7 places the 1 km test decides nothing the 1.5 km rule has not already; it is a safeguard.

**Wording** (Karl's choice, form C of three offered): "The place is on a river, and about {d2} km from the {river}." and "A river runs about {d} km from the place, which is about {d2} km from the {river}.", each with a `{name}` form. The S3.3 sentences are unchanged.

### 2. Templates v29

v28 frozen as `app/data/profile/profile_templates_v28.md` (force-added: the `data/` rule in `.gitignore`). New lines `S3.1.both_on`, `S3.1.both` and their `.noname` variants. They are optional (`wo07_rivers.BOTH_KEYS`, known to `wo04_fill.check_keys`), so earlier template versions still run.

### 3. What changes

`scripts/edop/whgmodal/whgm_wo08b_river_changes.py` profiles WO-08a's 231 places again (name-free, all river lines) and compares S3 with WO-08a's text. Output `output/edop/whgmodal/wo08b/changes.json`.

| Group | Changed |
|---|---|
| Samples, Levels 6 and 8 | 0 of 20 |
| Places on large rivers | 1 of 7 |
| WO-06 loci | 0 of 4 |
| GeoNames cities | 4 of 200 |

- **Varanasi:** − The place is about 4 km from the Ganges. + A river runs about 2 km from the place, which is about 4 km from the Ganges.
- **Evesham (GB):** − The place is about 18 km from the River Severn. + The place is on a river, and about 18 km from the River Severn.
- **Suchiapa (MX):** − The place is about 12 km from the Grijalva River. + The place is on a river, and about 12 km from the Grijalva River.
- **Yaroslavl (RU):** − The place is about 2 km from the Volga. + The place is on a river, and about 2 km from the Volga.
- **Vila do Conde (PT):** − The place is about 24 km from the Douro. + The place is on a river, and about 24 km from the Douro.

Yaroslavl and Vila do Conde were not in WO-08a's list: their named rivers were among the first 115, so they had lost the near river before WO-08a.

The samples' text did not change; all 40 sample files (Levels 6 and 8, with their response files) were rebuilt at v29 (`whgm_wo08_sample_records.py`): version, date and provenance only. The Swagger examples were regenerated at v29 (`whgm_wo08a_swagger_examples.py`): version and citation only.

### 4. Register

`docs/design/deferred_items_register.md` (repo `edop_design`, committed on its `main`, not pushed): the 107 Natural Earth rivers without an OpenStreetMap line (95 rivers, 12 lake centerlines) and how they might be found (ways tagged with the id, not only relations).

### 5. Deploy of WO-08a and WO-08b

By `docs/edop/_deploys/whgm_rivernames_alpha_deploy.md`, 21 Dec, every step done and checked:
- `rivernames` merged back into `v1` (`80f9ac9`, fast-forward from `fec7e35`); `v1` pushed (from `f56c024`, carrying WO-08's test commit); `main` untouched.
- Server checks: alpha tree clean at `f56c024`; the server's 115 river rows byte-identical to local; no idle transactions or locks.
- River table: a copy of the local table dumped (18 MB, sha256 `5367bd8b…4659c823`, the same at both ends), restored on the server as `gaz.osm_river_lines_new` (878 rows; the 115 live rows identical in it), then in one transaction `DELETE` 115 and `INSERT` 878 into `gaz.osm_river_lines`, `ANALYZE`; 878 rows, 25 MB, the old 115 unchanged; temporary table and server dump removed.
- Pull to `80f9ac9`; `docsite/api.md` regenerated, unchanged; restart (three workers up in 32 s, no errors); cache purge.
- Verified on the alpha: smoke tests 41 passed; Khartoum, Evesham, Varanasi and Tbilisi at Level 8, name-free, every section identical to local; Koblenz POST at Level 8 (2080420340; 7 used; other basin 2080420240, 4 points, same); Swagger's two examples at v29; Karl's browser check; 0.4 health and signature 0.4.
- Roles, settled during this deploy (Karl): CC runs every step without sudo, one at a time after Karl's OK; Karl runs the sudo lines.

## Tests

- `tests/test_whg_profile_route.py`: Evesham keeps "on a river" and names the Severn; Varanasi keeps a different nearer river before the Ganges; a side channel of the named river (Nevinnomyssk, the Kuban) is not a second river; Khartoum still names the Blue Nile; the Swagger examples match the route at v29.
- Full suite before the merge (`output/edop/whgmodal/wo08b_full_suite.txt`): 1156 passed, 62 skipped (the live-server tests), 3 failed in 12 min 49 s. The 3 are Dashboard Get signature UI tests (`tests/dashboard/test_get_signature_ui.py`), all timeouts (two 60 s waits for a page state, one 30 s wait for the button); the file passed 18 of 18 on its own, and Karl checked the behaviour in the browser. Nothing in WO-08a or WO-08b touches the Dashboard.

## Needs attention

- The Dashboard's Get signature UI tests can time out in a full run; their waits want a look.
- Dashboard: changing the level and back leaves Get signature enabled and the result tabs disabled, so the earlier results cannot be viewed again without a new fetch (Karl: acceptable, maybe unexpected); for the UX review. Once, a polity example did not load its first slice's signature; not reproduced.
- S3.3's "That river is much larger than any river within the basin." after a two-river S3.1 would be ambiguous if the much larger river were the unnamed one; not seen in the 231 places.
- The `edop_design` register commit is not pushed.
