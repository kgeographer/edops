# whgm WO-03 summary: alpha-ready profile route

2 Dec 2026. Spec `whgm_wo03_alpha-ready.md`; record `whgm_wo03_results.md`. Branch `whgmodal`; **not merged into `v1`, not deployed**: the merge, full suite and deploy follow review.

- **Done.** `/api/profile` speaks without a name ("This place sits at…", templates v24), gives river sentences for any place from a live lookup (a setting switches them off; the stopgap is gone), lists the sources it drew on (seven registry entries added), and its signature link points at the site named by `EDOPS_PUBLIC_URL`. With a name the nine sample places still match word for word. A WO-02 flaw is fixed: unit texts carried a literal `{name}`.
- **Rivers.** The lookup adds about 0.1 s (median 0.09 s, max 0.41 s); a request is about 1.65 s. S3.1 speaks for 9 of 50 WO-01 basins, 4 of 9 Dashboard examples and 2 of 11 random WHG places; names appear mainly at big rivers.
- **Sources rule.** A source is listed only when it contributed (a judgment to check; a silent river lookup does not credit HydroRIVERS). HydroSHEDS and One Earth terms are not checked.
- **Smoke tests** pass against a local alpha-mode server: 37 passed, 2 skipped (nginx only). One stale test expectation (LBDA in `not_applied`) was fixed.
- **Deploy list** (results): `geom_valid`, `lbda_climate`, `ne_coastline_10m`, and now the river tables (`gaz.rivers` 7.7 GB, `ne_rivers_10m`, `osm_river_lines`); the server has 113 GB free; the service must set `EDOPS_PUBLIC_URL`. Not run: the full suite.
- **For Opus:** the sources rule; the unchecked licences and the credit wording; the data-sources docs page; a locus (hull) request; whether anything blocks the alpha for Stephen.

**Gate.** Karl calls the route without a name, with a name, at a riverside place, with rivers off, and checks `sources`; `smoke_alpha.sh` passes locally.
