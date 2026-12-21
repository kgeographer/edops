# whgm WO-08b summary: keep the near river when a farther one is named; deploy with WO-08a

21 Dec 2026, branch `rivernames`, merged back into `v1` (`80f9ac9`) and deployed to the alpha with WO-08a the same day. Issue `edops` #5 (WO-08a: #4). Detail in `whgm_wo08b_results.md`.

## Done

- **Both sentences** (Karl's form C): where a nearer unnamed river is not the named one, S3.1 keeps it and adds the named river: "The place is on a river, and about 18 km from the River Severn." (Evesham); "A river runs about 2 km from the place, which is about 4 km from the Ganges." (Varanasi).
- **Same river:** a named river within 1.5 km is named alone, as before; otherwise a nearer reach within 1 km of the named river's OpenStreetMap line is that river (a side channel) and it is named once. Nevinnomyssk's side channel of the Kuban (0.1 km) is the case.
- **Templates v29** (v28 frozen): `S3.1.both_on`, `S3.1.both`, each with `.noname`; optional, so older templates still run.
- **What changes:** 5 of WO-08a's 231 places (Varanasi, Evesham, Suchiapa, Yaroslavl, Vila do Conde). No sample's text; the samples and the Swagger examples rebuilt at v29 (version and provenance only).
- **Register:** the 107 rivers without an OpenStreetMap line, in `edop_design`.
- **Deploy** of WO-08a and WO-08b by `docs/edop/_deploys/whgm_rivernames_alpha_deploy.md`: `gaz.osm_river_lines` replaced on the server in one transaction (115 to 878 rows, the 115 byte-identical), pull, restart, cache purge; every check passed.

## Findings

- A nearer unnamed river is by construction a smaller reach (class 5) than the named one (class 4 or larger), so it is nearly always a different river; the side-channel test is a safeguard.
- Yaroslavl (the Kotorosl beside the Volga) and Vila do Conde (the Ave, the Douro 24 km off) lost their near river before WO-08a; their named rivers were among the first 115.

## Gate

Passed 21 Dec. Karl chose the wording, read the list of changes, and on the alpha read Khartoum, Evesham and Varanasi and checked Swagger. Full suite before the merge: 1156 passed, 62 skipped, 3 Dashboard Get signature UI tests timed out; that file passed 18 of 18 on its own and Karl checked the behaviour in the browser.

## Needs attention

- The Dashboard's Get signature UI tests can time out in a full run; their waits want a look.
- Dashboard: changing the level and back leaves Get signature enabled and the result tabs disabled, so the earlier results cannot be viewed again without a new fetch (Karl: acceptable, maybe unexpected); for the UX review.
- S3.3's "That river is much larger…" after a two-river S3.1 would be ambiguous if the much larger river were the unnamed one; not seen in the 231 places.
