# whgm WO-08 summary: serve Level 8 profiles

19 Dec 2026, branch `level8`, merged back into `v1` (`f56c024`) and deployed to the alpha the same day. Detail in `whgm_wo08_results.md`. Issue `edops` #3 (sub-issue of `edop_design` #9); #1 and #2 closed.

## Done

- **Store:** the Level 8 rows (190,675 basins) in schema `profile` beside Level 6, with the new table `profile.progress`, locally and on the server; one dump, restored, copied in one transaction, counts checked; the temporary schema dropped.
- **Route:** `level=8` (GET and POST) profiles the Level 8 basin: `level_served` 8, no `level_note`; a basin not in the store is computed live and says so. GET with no level stays Level 6.
- **Loci:** `locus.py` takes the level; a Level 8 POST resolves the medoid and every point at Level 8. All four WO-06 fixtures give WO-07a's results, locally, in the tests and on the alpha.
- **Templates v28** (v27 frozen): a water-bodies basin says "Much of the basin is open water, with no rock mapped beneath it." where lakes cover 25% or more, else "No rock type is mapped for most of the basin." (Karl's rule); the catchment ratio has a thousands separator ("3,204 times").
- **Exemplars:** a Level 6 / Level 8 switch and a level label on the WHG tab of Using EDOPS; Level 8 records for the nine samples and Koblenz; both levels on the examples page. The samples are rebuilt by a script (`whgm_wo08_sample_records.py`), not the notebook.
- **Docs:** the route docs and the API guide say Level 8 is served and what changes between levels.
- **Deploy:** by `docs/edop/_deploys/whgm_level8_alpha_deploy.md`; every check passed.
- **Khartoum's river** traced (no change).

## Findings

- **Only 115 rivers can ever be named.** A name must pass the OpenStreetMap check, and `gaz.osm_river_lines` holds lines only for rivers near the 574 research points behind WO-07's river table; Natural Earth has 985 rivers with a Wikidata id. Khartoum's Blue Nile is one of the missing.
- **GLiM "Water Bodies" is mostly real lakes** (53% lake cover on average at Level 8), but not always: Alexandria's basin has 0.6%. Hence the 25% rule.
- **Level 6 text is unchanged** apart from the version, except where v28 applies (144 water-bodies basins, up to 388 with a ratio of 1,000 or more).
- **WHG will call Level 8 with no name** (Karl); that call was checked on the alpha, GET and POST.

## Gate

Passed 19 Dec: Karl read Tbilisi, Timbuktu and Koblenz at Level 8 on the alpha, and checked the WHG tab, the examples page, the API guide and Swagger. Full suite before the merge: 1151 passed, 62 skipped.

## Needs attention

- Fetch OpenStreetMap lines for all Natural Earth rivers (about 850 missing): a small work order of its own.
- Alexandria at Level 8: "No rock type is mapped…" beside "Karst outcrop covers up to about 100% of the basin"; maps disagree at that coast.
- Swagger's 200 example for `/api/profile` is `"string"` (no response model), GET and POST.
- `v1` has one commit beyond the alpha (the extended Level 8 POST test); not pushed.
