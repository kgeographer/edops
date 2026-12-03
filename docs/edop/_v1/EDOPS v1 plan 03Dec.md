# EDOPS v1 plan, Dec 2026 to Feb 2027

Draft of 2026-12-03, revising the draft of 2026-11-19.

## Summary

v1 delivers a profile endpoint WHG calls beside the public signature API, a reworked public site (splash, Dashboard, Using EDOPS, Data Explorer), at least one worked example that tests the instrument against an established result, and the documentation and licensing needed to use EDOPS.

Since 19 November: there is no dedicated `/whgmodal` endpoint. WHG's adapter already builds its modal from `/api/signature`, so EDOPS adds a public `/api/profile` beside it. The profile is generated on request in about 1.7 s, for any point, with or without a place name, river sentences included (whgm WO-01 to WO-03b). The profile store is deferred until the profile's facts are frozen. LBDA is served on every scope, including `scope=basin`. Licensing is settled in outline: CC BY-NC 4.0 for EDOPS's own contribution, ODbL where sources require it, a restrictive licence for the code.

Working time: 1–6 December; 12–25 December in Denver, settled and with few commitments, so part-time work; 29 December to early February. The Pitt meeting is proposed for 10–12 February but not confirmed. v1 ships on this schedule whether or not the meeting takes place.

## Contract lines

| Scope-of-services line | Status | v1 treatment |
| --- | --- | --- |
| Production hosting on a Hetzner VM (Nginx, PostgreSQL/PostGIS, FastAPI) | Done; v1 alpha service running | Maintain; document |
| Phase 1 prototype service at a public URL, JSON signature for any coordinate | Done | No change |
| Neighbourhood construction for a point | Done: single basin, buffer, basin ring; Cliopatria polities | No change |
| Phase 1 work plan and signature design specification | Done | No change |
| Live API with parameter controls, including areas and polities | Done except enriched coastality (bathymetry); GEDA and LBDA in Band T on all scopes; `sources` block; time limits | Propose descoping bathymetry; document Band E as built |
| Public demo page with experimental LLM narrative summaries | The Dashboard is the demo page; the LLM button is still out | Restore the button, fed by the profile's facts only, marked as generated |
| Documented rubric for parameter selection by use-case type | Not started | First case written from the worked examples |
| Documented validation with initial correspondence results | Scope unclear | Propose Pueblo as a known-answer test |
| WHG place-portal payload specification | Built: public `/api/profile` beside `/api/signature`; alpha deploy pending | Explainer for Stephen; refine from his testing |
| Platform design configuration for transfer to Pitt/ISHI | Not started | Propose rewording: "Documentation of the platform's design and configuration to support a possible future transfer to Pitt/ISHI, on terms to be agreed." |

## Work plan

**Must**
- ~~Edge cases WHG will hit.~~ **Done 19 Nov** (dash WO-10).
- ~~LBDA ingested through the registry and served on all scopes.~~ **Done** (reg WO-07/08; whgm WO-02). Still to do: Karl sets `MIN_CELLS_FOR_BAND`.
- **Profile route for WHG.** Built (whgm WO-01 to WO-03b). Remaining:
  - merge and alpha deploy (Karl);
  - the explainer and message to Stephen (open about the design having been informed by his public code);
  - refinement from his testing.
- **Worked example: Pueblo,** Chaco to the Rio Grande (`rubrics/Pueblo_notes.md`).
- **LLM paragraph** from the profile's facts; restore the demo button.
- **Documentation for v1:**
  - replace the 0.4 docs where they describe the Sandbox;
  - the API guide (profile route done);
  - the data-sources page with the seven new sources.
- **Licensing:**
  - a Licensing page (statement at the top, then each source with its licence, generated from the source registry);
  - LICENSE files for content (CC BY-NC 4.0, with the ODbL exception) and code;
  - HydroSHEDS attribution wording.
- **The harvest:** every "Needs attention" list, the deferred items register and the ideas raised in discussion, sorted into done, v1 and roadmap. The roadmap file delivered with v1 comes out of it.

**Should**
- Worked example: Ukraine as an audit of premises, if Pueblo holds.
- Rubric, first case, from the worked examples.
- Time series tab on the Dashboard (place-specific: variables and span for one place).
- Coverage map: temporal depth by basin in the Data Explorer, with a small version on the splash.
- Using EDOPS: intros for Societies, African Regions and WHG.
- Dashboard: a distinct look (colour), pending any larger redesign.

**Stretch**
- Profile store for Level 06 basins, built once the profile's facts are frozen. Content-independent tables (neighbours, flow, ecoregion shares) take minutes and can come first.
- Profile store and profiles for Level 08 basins.
- Validation study on Chandler–Modelski settlements, if ISHI asks for it.
- "Show me" guides on Using EDOPS.

## Schedule

| Period | Work |
| --- | --- |
| 1–6 Dec | Profile route (whgm WO-01 to WO-03b); licensing research; alpha deploy (Karl); explainer and message to Stephen |
| 7–11 Dec | Travel; Stephen tests on the alpha |
| 12–25 Dec | Denver, settled: part-time work (Stephen's feedback, start of the harvest, Licensing page) |
| 26–28 Dec | Travel |
| 29 Dec – mid Jan | Harvest; Licensing page; Stephen's feedback; LLM paragraph |
| January | Pueblo example; Ukraine if it holds; Time series tab; coverage map; docs |
| Late Jan – early Feb | Roadmap file, v1 deploy |
| 10–12 Feb (proposed, unconfirmed) | Pitt meeting |

## Parked or descoped

Not in v1; each becomes an entry in the roadmap file.

- A panel layout for the Dashboard, and its name.
- Areas tab; switching sources off; rule-written prose about time-varying values.
- Time series for polities and buffers; comparison of more than two places.
- Profiles for buffers, polities and loci (hulls); Band T in the profile.
- Level 08 profiles (a Level 8 request gets its Level 6 parent's profile meanwhile).
- Bathymetry and other enriched coastality.
- Regional datasets beyond GEDA and LBDA.
- A Galicia worked example.
- Batch or multi-place export of raw signatures.
- Unifying the two Band T paths.
- Porting the Workbench content into the Using page in place of frames.
- Mentoring and further development after the February meeting.

## Open questions

**For ISHI**
- February meeting: confirm 10–12 February, and in person or remote.
- What "validation with initial correspondence results" means; whether Pueblo as a known-answer test meets it.
- Is descoping bathymetry acceptable?
- The reworded platform line in the scope of services (via Ali).

**For Stephen**
- How the profile and signature fit his adapter; anything missing.
- Locus (hull) requests; his 50 km tight-locus threshold.
- Long Band T spans (about 0.4 MB for 2,000 years at Level 8).
- Level 8 profiles: needed, or is the Level 6 parent enough?

**For Karl**
- Keep Ukraine as the second example?
- The LLM paragraph: still Must, or Should?
- The Dashboard's name.
- Code licence: all rights reserved (public repo) or PolyForm Strict.
- Wording of the Licensing statement.
- `MIN_CELLS_FOR_BAND` for the regional atlases.
