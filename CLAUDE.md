# CLAUDE.md — EDOPS

Read this at the start of every session. It describes current project state, not history.
Session-by-session detail lives in `logs/session_log_YYYYMMDD.md`. Git commit notes may be useful.

**Session startup:** read this file for orientation, then the tracker for the active phase.
- `CLAUDE.md` (this file) — phase overview, architecture, conventions, pointers
- **v0.4 is live: tag `v0.4.2` (deployed 2026-10-29) plus later commits on `main`** (as of 2026-11-14 `main` is `v0.4.2` + 93 commits: the eyes-only WHG profile page and endpoint, the AWMC/Mapbox basemap fallback, a noindex dashboard stub). Prod = `edops-v4.service` on :8004, tree `/var/www/edops-v4`, branch `main`; v0.3 is retired. **Protect `main`: nothing from `v1` reaches it until the v1 deploy, when Karl decides.** Active work is on branch **`v1`**, the long-lived trunk for all v1 work (created 2026-11-14 at `regionality`'s tip; `regionality` was cut from `main`'s tip 2026-11-11 and `registry` and `geda` from it in turn, and all of that is inside `v1`'s history). Phases are branches cut from `v1`; see Branching below. Most recent `logs/session_log_*.md` has latest work; deploy runbook is `MAINTAIN_DEPLOY.md`.

** Work proceeds in phases, w/persisted items in subfolders of docs/edop and docs/cdop, Frozen references:**
- `docs/cdop/citykin/CITYKIN_tracker.md` — frozen reference (CDOP2/CITYKIN closed 2026-07-30)
- `docs/cdop/pilot/CDOP_PILOT_tracker.md` — frozen reference (CDOP Pilot closed 2026-07-27)
- `docs/edop/demo/DEMO_tracker.md` — frozen reference (DEMO closed 2026-07-18)
- `docs/design/deferred_items_register.md` — cross-phase parked items
- **Planning (since 2026-12-18):** GitHub Project board "Environmental Dimensions of Place" (project 3, `kgeographer`), linked to `edops` and `edop_design`. Planning issues go in `edop_design`, bugs in `edops`. Setup: `docs/design/plan_wo01_results.md`.
- **`docs/design/` is a clone of the private repo `edop_design`**, ignored by this repo. Nothing the app needs at run time may live there.
- `docs/{cdop|edop}/{phase}/wo{nn}_findings.md` — per-WO findings
- **Active phase — Using (branch `using`, cut from `v1`, not merged; the board and issues define scope):** content pages at `/using` and `/demonstrators`, written in plain Markdown in `app/content/{using,demonstrators}/` (`_splash.md` holds the intro and tiles; a `{figure NN}` line is a placeholder box); `societies.md` is the model page; `cc_*.md` are CC drafts kept for reference. Tile images are 4:3 in `app/static/images/using/` (Pueblo drawn by `scripts/edop/using/make_tile_pueblo.py`). Pueblo study: `docs/edop/_v1/using/pueblo_wo01*`; WO-01b item 1 (basin `hybas_id` and units, edops #9) is on `v1`, local, not pushed or deployed; item 2 (notebook fixes) not started. Latest detail: `logs/session_log_20261229.md`.
- **Latest phase — whgmodal (the public profile route for WHG; since 2026-12-01; the /profile phase closed 2026-12-21 with WO-08b):** `docs/edop/_v1/whgmodal/` (files `whgm_wo0N_*`; scripts in `scripts/edop/whgmodal/`). **Start with `whgm_wo08b_summary.md`**, then `whgm_wo08a_summary.md`, `whgm_wo08_summary.md` (Level 8 served), `whgm_wo07_summary.md` / `whgm_wo07a_results.md` (Level 8 trial) and `whgm_wo06a_summary.md` (loci); each WO has a spec, `_summary.md` and `_results.md`. Work is on `v1`; the replies to Stephen are in `docs/design/whgmodal/`. Detail: `logs/session_log_2026120{1,2,3,4,5}.md`, `logs/session_log_202612{16,18,21}.md`.
- **Active phase — Regionality:** `docs/edop/_v1/regionality/` (files prefixed `reg_`; scripts, notebooks and tests under `regionality/` subfolders). **Start with `reg_post-wo05-cc.md` (status after WO-05) and `reg_wo06_summary.md` / `reg_wo06_summary02.md`**; per-WO records are `reg_wo0{4,5,6,7,8}_results.md` and `_summary.md`, each ending in a "Needs attention" list. **LBDA (WO-07, WO-08) closed 2026-11-20: start with `reg_wo08_summary.md` and `reg_wo07_summary.md`.**
- **Active phase — Dashboard (design begun 2026-11-14, build since 2026-11-15; WO-01 to WO-10 done; branch `dashboard`, cut from `v1`):** `docs/edop/_v1/dashboard/` — **read `pre-design_notes_cc.md` there first** (the brief for the design sessions with Fable; Karl's voice), then `dash_wo10_summary.md` (the latest work order; each `dash_wo0N_*` has a spec, a `_summary.md` and a `_results.md` ending in a needs-attention list; Fable drafts the specs; no tracker yet); sibling `dashboard/` dirs under `docs/design/`, `notebooks/edop/`, `output/edop/`, `scripts/edop/`, `tests/` — **design material and WO-02 results: start with `docs/design/dashboard/wo02_summary.md`**

**Logging convention (all phases).** The detailed, technical record of a work order lives in its
`wo{nn}_findings.md`. Trackers and session logs carry **top-level summary + a pointer to the findings
file**, not a re-derivation of it. When closing a WO: update the phase tracker's roadmap row, add/replace
a short WO subsection, reset the one-line "Last updated" stamp, and fold any settled forward-looking note
into the tracker's *Locked decisions* / *Deferred* **in the same edit** — never leave a resolved question
live elsewhere. Keep each tracker's "You are here" to the current WO only. (Older tracker sections that
predate this convention are grandfathered; new WOs get summary + `findings:` link.)

---

## What this project is

**EDOPS** (Environmental Dimensions of Place Service) is a FastAPI service that delivers
structured environmental "signatures" for any location on Earth. Signatures characterize a
drainage basin — or a set of basins for areal queries like a basin ring, buffer neighborhood,
or historical polity — using BasinATLAS variables covering hydrology, climate baselines,
terrain, and ecoregions, plus temporal enrichment layers: LMR v2.1 paleoclimate, HYDE 3.5 land-use
history (the stored data is 3.5; older docs, the catalog and the UI still say 3.4), eVolv2k v4 volcanic forcing and, for
Eurasia, GEDA summer drought.

EDOPS is the active component of **Computing Place** (CEDOP), a spatial humanities research
platform. The companion CDOP (Cultural Dimensions of Place) component is deferred; its
earlier exploratory scripts are archived in the `cedop`. Some preliminary CDOP work surfaces in the current workbench.html page

Research framing: `documentation/EDOP_summary_v04.md`

---

## Research phases

| Phase                       | Status                          | Key product |
|-----------------------------|---------------------------------|---|
| 1 — Signature development   | complete                        | `/api/signature`, `sandbox.html`, variable catalog v0.3 |
| 2 — Characterization / CHAR | complete                        | `explorer.html`, EDA/ESDA findings |
| 3 — Areas                   | complete 2026-06-30             | `engine.py` — resolver → aggregator → payload; `AREAS_tracker.md` (frozen ref) |
| Surface                     | complete 2026-07-10             | `sandbox_v3.html` at `/sandbox/lookup3`; see `SURFACE_tracker.md` (frozen ref) |
| Demo                        | complete 2026-07-18             | `sandbox_v3.html` polish; similarity instrument; see `DEMO_tracker.md` (frozen ref) |
| CDOP1 — pilot               | complete 2026-07-27             | `cdop_pilot.html`; L08 lens index; WO1–WO8d environment↔culture arc; frozen ref, see `CDOP_PILOT_tracker.md` |
| CDOP2 — CITYKIN             | complete 2026-07-30             | WH Cities retrieval head (3 lenses: precip/temp/terrain regime), a 4th sandbox Similarity-panel lens (basin-scale Terrain regime), and the Societies-tab PCA-cluster replacement (meter-bar + donut environment display, WO4); frozen ref, see `CITYKIN_tracker.md` |
| Reorg (housekeeping)        | complete 2026-08-03             | new canonical routes (`/sandbox`, `/explorer`, `/workbench`); unified EDOPS header; `sandbox.html` retired. **Live since the 2026-09-08 v0.4 cutover** |
| DOCS_v4                     | complete 2026-08-24             | Full documentation/legibility pass — MkDocs site, generated Codebook/API Guide, help-icon harness, all walkthroughs + screenshots. **Live since the 2026-09-08 v0.4 cutover** |
| kgreview                    | complete 2026-08-30             | `docs/TODO_kgreview.md` backlog closed; broadened into a general legibility/UX pass — Cliopatria header/nav parity, `.text-muted` removal, Workbench WH Cities copy + ecoregion→Wiki lookup, explorer histogram fix, Sandbox terrain ramp, Sandbox Polities Cities/Countries layers. Merged to `main` `0fdb283` |
| **v0.4 deploy**             | **LIVE 2026-09-08**; frozen `v0.4.2` 2026-10-29 (`v0.4.1` 2026-10-25); v0.3 retired | blue-green cutover to `edops-v4.service` :8004; `logs/session_log_2026090{7,8}.md`, `logs/session_log_20260830_deploy.md`, `MAINTAIN_DEPLOY.md` |
| **African Regions tab**     | **complete** 2026-09-06; **live 2026-09-08** | Workbench tab (own MapLibre map; Lovejoy pre-colonial African subregions, variable painting, D-PLACE societies, areal signature + distinctiveness readout); `docs/edop/workbench/workplan_africa.md` (full record) |
| 4 — Correspondence testing  | pilot feature in workbench.html | D-PLACE / Seshat / Cliopatria |
| **Dashboard**               | **build under way** (design with Fable from 2026-11-14; WO-01 to WO-10 done 2026-11-14 to 19 on `dashboard`, cut from `v1`; the old `dashboard` branch was retired, its work is in `main`) | new splash (`/edops`), the Dashboard (`/dashboard`, cloned from the Sandbox: map-first, Profile tab, permalinks) and a `/using` placeholder; reuses the Sandbox/Workbench backend |
| **Regionality** (regional / non-global temporal data) | **interim stop 2026-11-14** (done on `regionality`, `registry`, `geda`; now inside `v1`); **WO-07 LBDA** built 2026-11-19 to 20 on branch `lbda`; **WO-08** its finishing items (early gaps named, cell-count table for the band threshold, docs, baseline cases) | source registry (YAML) consulted by the engine; GEDA (Great Eurasian Drought Atlas) served in Band T on the engine path and on all three scopes of `/api/signature`; WO-01 to WO-06; remaining: catalog completeness, unifying the public basin path's Band T, showing GEDA (done on the Dashboard in WO-05; the Sandbox still ignores it), pre-v1 docs check |

---

## Current work

**Profile route for WHG: live (2026-12-05).** `/api/profile` on the v1 alpha is called by WHG's invitation-only v4 beta, so
**the alpha has an outside consumer**: treat response shape changes, restarts and deploys with that in mind. GET takes one point,
**POST** several points for one place (a WHG locus: the medoid's basin is profiled, points over 5 km from it or past 10 are set
aside, other basins are named with their flow relation; `scripts/edop/whg/locus.py`). Both take `level=6|8` (default 6); **WHG calls
Level 8 with no name.** The store (schema `profile`) holds both levels (16,397 + 190,675 basins); a basin not in it is computed live
and says so (`store_fallback` / `store_built`). Level is a parameter in `scripts/edop/whg/level.py`. Rebuild the store after any
change to the signature, the engine's status rule or the source tables (Level 8 takes about 5 h, build on the laptop, not the
server), then reload it on the server. River sentences are written per request (`scripts/edop/whg/wo07_rivers.py`): a river is named
through Natural Earth, a Wikidata label and an OpenStreetMap line (`gaz.osm_river_lines`, 878 of Natural Earth's 985 rivers, fetched
by `wo08_osm_rivers.py`), and a nearer unnamed river is kept beside a farther named one; new river lines need a restart, not a
rebuild. Templates are v29 (`app/data/profile/profile_templates.md`; earlier versions frozen beside it). Swagger has real Level 8
examples (Tbilisi GET, Koblenz POST). Profile calls are written to `public.query_log`. Samples (`app/static/profiles/`, both
levels, Koblenz included) are rebuilt by `scripts/edop/whgmodal/whgm_wo08_sample_records.py` when the templates change. Unlisted
example calls: `/static/profile-examples.html`. **The alpha runs `80f9ac9`; `origin/v1` is at `844d37b` (docs only since).**

**Next:** WHG's response to the reply to Stephen. Other candidates: template wording sign-off; the register's "Profile route" rows
(including the v1 release note on the 404 body and the 107 rivers without a line); `edops` #6 (three Dashboard browser tests time
out in the full suite); the v1 deploy (about late January or February 2027). Working rule for work orders: step through items,
write summary and results, pause before committing; CC runs every non-sudo deploy step after Karl's OK per step.

**Regionality (interim stop 2026-11-14).** Done on `regionality`, `registry` and `geda`, now inside `v1`. Goal: serve datasets without global coverage through a
source registry. **Done:** `documentation/EDOPS_source_registry.yaml` (ten sources with LBDA, WO-07; the YAML is the only copy) read by
`scripts/edop/areas/source_registry.py`, whose `check()` judges a source's years, footprint (GEDA's cells) and coverage
rule for a request; `aggregate_band_t` split into one function per source (HYDE, LMR, eVolv2k, GEDA); every response carries
a top-level `sources` block (`used` / `not_applied` with reasons) and `meta.data_sources` lists all sources; GEDA
(`temporal.geda_climate`, 28,970 cells, 1000–2020 CE, Eurasia) is returned as `geda_scpdsi` rows on the engine path
(`/api/areas`, public `scope=buffer|area`) and as `signature_bands.T.geda_scpdsi` on public `scope=basin`;
`signature_version` is "0.5" (it holds through GEDA; the number moves to 1.0 at the v1 deploy). The regression baseline is
`tests/regionality/baseline.py` + `baseline_reference/` (16 gzipped payloads; additions are allowed, changes need a
deliberate re-capture with Karl's approval). The Sandbox page itself is unchanged from `main`; it receives the GEDA rows
and ignores them (its Band T badge counts them). **Not done:** unifying the public basin path's Band T (LMR nearest cell,
HYDE centroid rule) with the engine's blocks (assessment: `reg_wo06_results.md`); catalog completeness (every returnable
variable needs a catalog row and key); showing GEDA (done on the Dashboard in WO-05, not the Sandbox); SQL built from polygon text in the older Band T blocks; the pre-v1
docs check. `temporal.geda_climate` is on the server (loaded for the v1 alpha).

**LBDA (reg WO-07 and WO-08, closed 2026-11-20; branch `lbda`, merged back into `v1`).** The Living Blended Drought Atlas v3 (June–August PMDI, contiguous US, 0–2025 CE, not standardized, not comparable with GEDA's scPDSI) is `temporal.lbda_climate` (loader `scripts/edop/regionality/load_lbda.py`; characterization `data/lbda_v3/LBDA-v3_characterization.md`, gitignored) and is served in Band T on the engine path (`/api/areas`, the buffer and area scopes of `/api/signature`), on `scope=basin` (whgmodal WO-02) and shown on the Dashboard. The grid is not complete in early years (722 cells in year 0, all by 1473), so coverage is judged year by year: the span is clipped to the years that meet the floor, the `sources` block carries `years: {requested, returned}` and names early years that cover clearly less of the area. The regression baseline and the older exact-list tests allow sources added later. LBDA tests: `tests/lbda`, `pytest -m lbda`. Open: the band threshold `MIN_CELLS_FOR_BAND`, placeholder wording, and loading the table to the server before any deploy.

**Dashboard phase (design begun 2026-11-14, build since 2026-11-15; branch `dashboard`, cut from `v1`, on origin).** The brief is
`docs/edop/_v1/dashboard/pre-design_notes_cc.md`; its file list matches `docs/design/_xfer/` (copies for the desktop project;
not canonical). Goal: a general-purpose front door for `edops.computingplace.org`, more broadly useful than the Sandbox /
Workbench / Explorer trio; Explorer stays as is. Process: design with Opus or Fable, then work orders (Fable drafts, CC builds
one item at a time, Karl judges the feel in a browser); the Dashboard started as a **copy** of `sandbox.html` and the
Sandbox page file is untouched (the version pill text changed app-wide). Backend (engine, routes, public API) survives intact.
Work orders: **WO-01** cost of Level 08 profiles (an estimate, no build: about 4 days by the per-request path with the
ecoregion query and signature reuse fixed, about 93 as built; `basin06`/`basin08` have no index on `hybas_id`; stored basin
profiles should hold ingredients with the paragraph assembled per place; a second model estimates under a day per level for
an in-process bulk build, unverified; items 3 and 4 open); **WO-02** permalink estimate; **WO-03** splash, Dashboard clone,
URL handoff, permalink button; **WO-04** map-first arrival, the Get signature rule, `/api/profile` with the point, one
version setting; **WO-05** GEDA block and a sources line in Band T, Get signature shows the Signature tab, span
measurements (no caution built: a time-series design comes first), polity example dropdown stays usable, and out-of-date results settled 2026-11-17 as a
rule (item 4): any change of place, scope, radius or level disables the result tabs; the button reads "Get new signature";
**WO-06** time series, preliminary questions (measurement only; the design note `time-series_design note.md`); **WO-07** span
gates and a look at the edge, with the HYDE query reshaped; **WO-08** HYDE as a line chart, a server time limit on Band T,
lighter polity slice steps, an option to skip HYDE histograms; **WO-09** v1 alpha preparation (below); **WO-10** edge cases: a point outside every basin but within 5 km of one is moved to it and the response says so (`point_moved`), one 404 body with a reason, a plain 422 (detail in `dash_wo10_summary.md`).

What exists: a new splash (`app/templates/edops.html`, at `/edops`, and at `/` when the host contains "edops") with two
example dropdowns and three tiles; the Dashboard (`dashboard.html` at `/dashboard`, `noindex`, keeps the Sandbox's element
ids); the Using EDOPS page (`/using`: Overview, Societies, African Regions, Pueblo, WHG; the first two show `workbench.html` in embed mode at `/using/societies` and `/using/africa`; WHG holds the sample profiles, `/profiles` redirects there); `app/web/dashboard_examples.json` (9 settlements and 8 polities, one list feeding both
dropdowns; Tristan da Cunha and San Francisco are not examples); `app/static/js/edops_permalink.js` (URL codec, version
`v=1`), `edops_profile.js` (profile rendering) and `app/static/css/dashboard.css`; the internal route
`/api/profile?level=6&hybas_id=…[&lat=&lon=]` (`app/api/routes_dashboard.py`; it reads the ten sample records in
`app/static/profiles/` now, a database table later, and returns a sample record only for the place it describes);
`EDOPS_VERSION_LABEL` (default "v1.0 alpha", `app/settings.py`) feeds the splash and every page header. The shared header
partial has the pills for Dashboard, Using EDOPS and Data Explorer (Sandbox and Workbench keep their own). Behaviour: every way of choosing a place (example, WHG lookup,
polity search) lands on the Map tab zoomed to the basin, the query runs by itself and the other tabs fill; Get signature is
enabled only when the controls differ from the last successful run (it reads "Get new signature" once results exist for the place), and a change of scope, radius or level disables the six result tabs until it is pressed; a link `/dashboard?lat=…&lon=…&name=…` (parameters in the
codec's header) opens a place and a tab, and the Copy link button builds one from the last run; arrivals log as
`src=link`; polities have no Profile tab. Band T on the Signature tab (WO-05): a line "Available for this query: …" with
a sentence for each exception (low coverage, HYDE's nearest step, not applied and why), and a GEDA block after LMR (own
histogram and slider, observed years 1990 to 2020 shaded, caveats from the payload); the slider year shows under each
Band T histogram and as a marker on the line chart; pressing Get signature shows the Signature tab (automatic runs stay on
the map). Wording of the GEDA block and the sources line is placeholder. **Band T limits (WO-07, WO-08):** HYDE is one line chart (cropland, pasture, rangeland; grazing is in the payload,
not drawn). A buffer's span warns above 9 HYDE steps (`edops_span_gate.js`); single basin and ring have no step limit. A
polity's span is its slice's own dates (a polity link ignores `from_year`/`to_year`); a slice whose estimated Band T time is
over 5 s disables Get signature ("Untick T to continue"). A server time limit (20 s, `EDOPS_BAND_T_TIME_LIMIT_S`) stops
HYDE in the engine and answers 504. Polity slice steps ask `/api/areas` with `members_only=true`, and the Dashboard sends
`skip_hyde_distribution=true` (both off by default for every other caller). Detail: `dash_wo07_summary.md`, `dash_wo08_summary.md`.

**v1 alpha mode (WO-09):** `EDOPS_SITE_MODE=v1alpha` (`app/site_mode.py`, per request, set on the alpha service only): the 0.4 pages answer 404 with a pointer to the live 0.4 site, every response is noindex (plus `/robots.txt`), a banner on the new pages, no Google tag, and query-log rows marked `site = 'v1alpha'` (a nullable column added to `public.query_log`; 0.4 leaves it null). Tests run in normal mode whatever `.env` says. The Dashboard has a Time series stub tab; the Atlas is now a Data Explorer tab (`edops_atlas.js`). **Deployed 2026-11-18 at https://edopsv1a.computingplace.org** (service `edops-v1a`, :8005, tree `/var/www/edops-v1a` on branch `v1`, `smoke_alpha.sh`); how it is built and updated: `MAINTAIN_DEPLOY.md` §H, `dash_wo09_results.md`.

Open: **time series:** a time-series UX design (Karl, Opus, then CC; possibly a "Time series" feature, perhaps API-only; the
Dashboard has a stub tab for it); the biggest polity slices (Canada-sized)
are still over the 5 s ceiling (only the 20 s limit stops them; `dash_wo08_results.md`); the profile store (where the 16,000 Level 06 profiles live: a database table recommended); the About
modal and the Computing Place tile still say v0.4.

**Design material:** `docs/design/dashboard/` (in `edop_design`). `sandbox_cheatsheet.md` — the code-cited map of what the
Sandbox does, written for Opus; reconciled with v0.4.2 on 2026-10-29 (`wo01_reconcile docs and cheat sheet.md`,
`wo01_report.md`); **update it in the same step as any app change that alters documented behaviour.**
`main_changes_log.md` is closed (that housekeeping shipped as v0.4.2). `examples/` — 9 trimmed responses; refresh
them and re-check citations with `scripts/edop/dashboard/{make_cheatsheet_examples,check_cheatsheet_citations}.py`
after material changes to `sandbox.html` or `engine.py`. `edops_docs_for_opus.md` is `docsite/` concatenated
(`make_docs_markdown.py`).

**WO-02 — statement inventory, tier 1 (complete 2026-10-31; Opus is reviewing).** Question: what true statements
can be derived by rule from one `/api/areas` payload? **Start with `docs/design/dashboard/wo02_summary.md`**, then
`notebooks/edop/dashboard/wo02_master_table.csv` (54 statement types in 9 families, one row each) and
`wo02_results.md` (family sections, issues 1 to 8). Rules `scripts/edop/dashboard/wo02_rules_*.py`; notebooks
`wo02_step2_*` and `wo02_s3_01..09`; payloads and manifests in `output/edop/dashboard/wo02/` (gitignored; 
`wo02_harvest.py` regenerates, local server only). Karl runs notebook cells; after editing a rules module restart the
kernel and re-run the cells feeding cell 9, or the master table keeps stale text. Findings that shape the
dashboard: buffers cause a disproportionate share of anomalies; 18 of 54 statements need per-variable knowledge the
payload lacks (the friendly-name crosswalk is a separate, not yet written work order); wording that needs a cutoff
flips under sweeps, so most fall back to stating the number alone; HYDE grazing is not pasture plus rangeland in the
source; LMR spreads are comparable to the anomalies (Karl to discuss with Opus). `wo02_comprehension_check.md`
(10 questions and key) is for testing Opus only if it struggles.

**Next (dashboard):** Karl's browser check and tweaks of the Dashboard (WO-03 to WO-10); the LBDA open points (band threshold, wording, `scope=basin`); the time-series design; tracing the Polities controls (slice step, bands) against the reset rule; in the UX review, whether bands and timespan changes should disable the result tabs (they do not now); the profile store design; typed lookup on the splash and the Using tile essays (out of scope so far); feedback on the live v1 alpha; Opus review of WO-02; the crosswalk work order (Karl is writing "meaning summaries" from the data
source docs); tier 2 statements (Context and Similarity); a selection experiment and a small user test; possibly an
LLM prose layer fed by the rule statements (API, BYOK for v1; caveats must reach the prose, chosen by the rules).
Cheat sheet corrections found by WO-02 are queued in `wo02_results.md`, not yet made. A preliminary spec for a WHG-tuned basin-ring "environmental profile" (per-basin distributions, no aggregates; rules derive the relations) is in `docs/design/dashboard/whg_ring_profile_spec_prelim.md`, to be revisited before work starts. Regional datasets are under
Regionality above; GEDA is shown on the Dashboard (WO-05). Seed docs (not merged) remain on
remote branch `claude/remote-phone-file-access-hvttai`: `docs/edop/regional/{regional_layers_framing,drought_atlas_memo}.md`.

**Production:** the v0.4 line (`v0.4.2` plus later `main` commits, including the eyes-only WHG profile page). `edops-v4.service` :8004, tree `/var/www/edops-v4` (branch `main`), venv
`/home/karlg/envs/cedop-v4`; serves `edops.computingplace.org`, `computingplace.org`, `edops04.computingplace.org`.
DB is the shared live `cedop` (PostgreSQL 17); every v0.4 object was added additively
(`v_basin0{6,8}_persist_rev2`, `gaz.{geonames_cities,admin0,wh_cities_terrain,ccodes}`, `public.basin08_scores`,
`temporal.polity_basin08_crosswalk`, `gaz."Ecoregions2017".oneearth_slug`, `public.query_log`). nginx: HTTP/2,
gzip, `/api/` `proxy_cache` (6h, `X-Cache-Status`) — full record `MAINTAIN_DEPLOY.md` §F. **The v1 alpha** (eyes-only, edopsv1a.computingplace.org) runs beside it from branch `v1` as `edops-v1a.service` on :8005; it shares the `cedop` database (additive objects only) and never touches `main`.

**African Regions** — Workbench tab, **complete** (built for Braga 2026-09-23). Own MapLibre map;
Lovejoy pre-colonial African subregions + article rationale, variable painting, D-PLACE
societies, areal signature per region + a position-not-dispersion distinctiveness readout, a
core-share/`split` dispersion badge. Full WO-by-WO record: `docs/edop/workbench/workplan_africa.md`;
session detail `logs/session_log_2026090{1,2,3,6}.md`.

**Analytics:** the GA tag lives in `app/templates/_ga.html` — include it in the head of any new standalone page
(pages extending `base_cedop.html` already get it). Signature query logging: `app/query_log.py` →
`public.query_log`; Sandbox `Get signature` sends `src=ui` + `place_name`, the GUI's parallel duplicates are
`src=ui_aux` (not logged), untagged calls log as `api`.

**Open:** `MAINTAIN_DEPLOY.md` §E server-hardening backlog. **Repo-org direction settled** (not acted on): extract
the CP entry point (`index.html`, `about.html`) to a small static site of its own so CP-level content stops
riding EDOPS deploys — don't rename this repo, don't monorepo (won't fit a future CDOP). See
`logs/session_log_20260908.md`.

**Branching (plan agreed 2026-11-14).** `main` is the deployed line (`v0.4.2` + later commits) and is protected: the
server deploys with `git pull --ff-only origin main`, so whatever is on `main` ships, and the only protection is that
nothing unfinished is merged into it. **`v1`** is the long-lived trunk for all v1 work: a direct child of `main`, created
2026-11-14 at `regionality`'s tip. Phases and work orders are branches cut from `v1` (the Dashboard phase is on `dashboard`,
cut from `v1`) and are merged back into `v1` when accepted ("merge `X` back into `v1`"). `regionality`,
`registry` and `geda` are inside `v1`'s history and are not used further; new regional work would branch from `v1`.
- **Hotfix flow** (kept to a minimum): fix on a short branch cut from `main`, merge it into `main`, deploy by pull; then
  merge `main` into `v1`, and `v1` into any active child branches. Flow runs one way down (`main` → `v1` → children);
  children merge back up into `v1`. A child that has not yet received a hotfix is not affected or broken by it.
- **Merges, not rebases,** on `v1` and its children (a rebase rewrites history and disturbs anything cut from it).
- **At the v1 deploy:** merge `main` into `v1` one last time, then `v1` into `main` (no new commit needed if `main` has not
  moved); the server then pulls as usual. Not done, discussed as optional hardening: GitHub branch protection on `main`, and
  deploying from a tag or a `release` branch so an accidental pull cannot ship unfinished work.
- Commit, merge and push are separate asks. Tags: `v0.3`, `v0.4` (cutover marker), `v0.4.1` and `v0.4.2` (releases).
- `whgmodal`, `riverfix`, `larder` (profile route work, December 2026): all inside `v1`; not used further.
- `main`, `using` and `dashboard` still track `docs/design/`: merge `v1` into a branch before checking it out; do not check out `main` locally before the v1 deploy.
- `loci` (whgm WO-05 to WO-06a, 16 Dec): merged back into `v1` (`38e2b76`); not used further. `using` (Using EDOPS material, cut from `v1` 16 Dec): not merged. Keep each phase's material on its own branch; commit stragglers before starting new work.
- Branches as of 2026-11-20: `main` (v0.4.2 and later `main` commits; untouched by v1 work), `v1` (trunk; holds the whole Dashboard phase since 2026-11-18, and is what the v1 alpha runs), `dashboard` (Dashboard phase; behind `v1` by the `lbda` merge until `v1` is merged into it; on origin), `lbda` (reg WO-07 and WO-08; merged back into `v1` 2026-11-20; local, not pushed), `regionality`, `registry`, `geda` (history; all on origin) and
  the `claude/…` remote seed-docs branch. Retired (everything real in them is in `main`): the earlier `dashboard`, `mapfix`, `mapfix2`,
  `042`, the `whg-profile` branches. Older cleanup list: `logs/branch_cleanup_20261025.txt`.

**What v0.4 contains (DOCS_v4 + kgreview + deploy fixes):** MkDocs live in-repo (`docsite/` source, `mkdocs.yml`,
`site/` build output gitignored) with a generated Codebook
(`scripts/edop/docsite/generate_codebook.py`) and a generated API Guide
(`scripts/edop/docsite/generate_api_guide.py` → `docsite/api.md`) — both sourced from live code
(the variable catalog TSV; the public route set + docstrings) rather than hand-maintained.
Swagger (`/api/schema`) is a custom-styled route reading that same route metadata. Public API
surface is exactly `/health` and `/signature` (`/area` and `/area`s made internal 2026-09-14 —
`scope=buffer`/`scope=area` on `/signature` cover that ground publicly now; `/area`/`/areas`
remain live, GUI/internal-only, `include_in_schema=False`) — everything else marked the same
way; lat/lon are range-validated. The `/api/areas` resolver parameter is
`scope` (not the old `type`) throughout — request parameter, response envelope key, code
identifiers, docs prose; "neighborhood" has been fully retired. Codebook rows for
BasinATLAS-sourced variables link to their own page in the provider's PDF catalog
(`scripts/edop/docsite/split_basinatlas_catalog.py`). A full "About EDOPS" specificity ladder
exists (in-app modal → `docsite/project.md` → `docsite/data-sources.md` →
`documentation/EDOP_summary_v04.md`, each linking out rather than duplicating). **`app/api/
routes.py` (formerly ~4000 lines) no longer exists** — split into `routes_common.py`,
`routes_cliopatria.py`, `routes_explorer.py`, `routes_workbench.py`, `routes_sandbox.py`. Two
working-reference docs in `docs/edop/` worth consulting rather than re-deriving:
`pageload_explorer.txt` (on-load + variable-selection pseudocode) and `routes_audit.txt` (regenerate
after any route change: `python scripts/edop/routes_audit.py docs/edop/routes_audit.txt`). `app/static/basinatlas_pages/` (gitignored, ~13MB split-PDF
output) is in `MAINTAIN_DEPLOY.md`'s rsync asset list and was deployed to `edops04` in the v0.4
dry run — see that file (repo root, gitignored, Karl's personal maintain/deploy reference) for
the full asset list and the signature-update-to-docs propagation steps.

Help icons across all three pages are normalized onto a single three-mode harness (tooltip /
toggle-panel / modal, each with its own decorator icon, auto-wiring via MutationObserver) — see
`app/static/js/edops_help.js`. All three docsite walkthrough/reference pages (Sandbox settlement,
Sandbox polity, Reading a signature) are complete with screenshots. Session-by-session detail:
`logs/session_log_YYYYMMDD.md`.

**Engine** (`scripts/edop/areas/engine.py`) — stable; four public entry points:
- `areal_signature(lat, lon, radius_km, conn, ...)` — buffer
- `areal_signature_polygon(geom_wkt, conn, ...)` — polygon/polity; served on `GET /api/area`
- `single_basin_signature(lat, lon, conn, ...)` — HTTP-wired via `scope=single_basin`
- `basin_ring_signature(lat, lon, conn, ...)` — HTTP-wired via `scope=basin_ring`

Two independent temporal axes: `resolver_year` (polity boundary) and Band T span (`from_year`/`to_year`).

Band T is one function per source (`_band_t_hyde`, `_band_t_lmr`, `_band_t_evolv2k`, `_band_t_geda`, called by
`aggregate_band_t`), each asking the source registry (`documentation/EDOPS_source_registry.yaml`, read by
`scripts/edop/areas/source_registry.py`) whether it applies; `check()` judges years, footprint and coverage rule. `_band_t_hyde`
fetches one row per cell with each variable's array sliced to the span's steps (the overlap computed once) and reduces per step in numpy
(reshaped 2026-11-17: 63 s to 7 s for Northern Song over 1,000 years). A 20 s time limit (`BAND_T_TIME_LIMIT_S`) stops it with
`BandTTimeLimit`; `hyde_distribution=False` leaves out its histograms.
`band_t_geda_for_point` serves public `scope=basin`; that route's LMR and HYDE still run on the older code in
`app/db/{temporal,hyde}.py` (nearest cell, centroid rule), so the two paths differ in method (see `reg_wo06_results.md`).

**`db_utils.read_areas_tsv(path, **kwargs)`** — always use instead of bare `pd.read_csv` for any
TSV with `hybas_id` or `dominant_hybas_id`; forces Int64.

---

## Architecture

```
app/
├── main.py              # FastAPI app
├── api/routes_{sandbox,common,cliopatria,explorer,workbench}.py  # All REST endpoints,
│   #   split by page 2026-08-16 (routes.py no longer exists) — common.py holds routes/helpers
│   #   shared across ≥2 pages; see docs/edop/routes_audit.txt for the classification
├── db/
│   ├── connection.py    # db_connect()
│   └── signature.py     # Core signature query; loads codebook at startup
├── web/pages.py         # Jinja2 page routes
├── templates/
│   ├── sandbox.html     # Sandbox page — Demo phase product; current focus (renamed from
│   │                     #   sandbox_v3.html 2026-08-15; old retired Lookup page is
│   │                     #   sandbox_v03.html, unreferenced by any route)
│   ├── dashboard.html   # Dashboard page (/dashboard, noindex): a clone of sandbox.html — map-first arrival, Profile tab, permalinks (see Current work)
│   ├── using.html       # Using EDOPS page (/using, placeholder, noindex)
│   ├── explorer.html    # Explorer page — Phase 2 product
│   ├── workbench.html   # Workbench page — standalone doc like the other two (2026-08-07;
│   │                     #   formerly base.html-extending, base.html deleted, nothing else used it)
│   ├── cliopatria.html  # Cliopatria polity viewer — eyes-only for ISHI; Phase 4 precursor
│   └── ...
└── static/
    ├── css/site.css      # cross-page shared rules (nav pills, tiles, help-tooltip harness)
    ├── css/{explorer,sandbox,workbench}.css  # page-scoped (2026-08-07 CSS reorg; ex-inline <style> blocks)
    ├── js/edops_help.js  # shared help-icon harness — tooltip/toggle/modal modes, see Current state, above
    ├── explorer/        # PMTiles, GeoJSON, HYDE tiles (gitignored — rsync only)
    └── ...

mkdocs_hooks.py           # MkDocs post-build hook (2026-08-07) — overrides Material's hardcoded
                          #   sidebar-dock breakpoint via regex on the compiled CSS; re-verify on
                          #   mkdocs-material version bumps and nav: structure changes
mkdocs.yml               # MkDocs config — docs_dir: docsite/, site_dir: site/ (v0.4 docs, 2026-08-05)
docsite/                 # MkDocs source (tracked) — one page per DOCSv4 TODO §5 section, nav in
                          #   per-surface subtrees (Sandbox/Data Explorer/Workbench); similarity.md
                          #   is a new top-level page (2026-08-08); javascripts/{embed,external-links}.js
                          #   codebook.md is generated (scripts/edop/docsite/generate_codebook.py
                          #   from the variable catalog TSV) — do not hand-edit it, edit the script
site/                    # `mkdocs build` output (gitignored) — served at /docs via a StaticFiles
                          #   mount in main.py. `mkdocs serve` (live preview) and this are two
                          #   separate things reading from different places — see Key endpoints.
documentation/           # Public-facing docs (tracked)
docs/                    # Design docs and WIP — gitignored with exceptions:
docs/edop/areas/         #   Areas tracker (frozen ref) + findings (tracked)
docs/edop/engine/        #   Work-order specs (tracked)
docs/edop/surface/       #   Surface tracker + findings (tracked; frozen ref)
docs/edop/demo/          #   Demo tracker + findings (tracked)
docs/edop/_v1/           #   V1 development (tracked): dashboard/ (the Dashboard phase: brief, `dash_wo0N_*` specs, results and summaries; built on branch `dashboard`), whgmodal/ (the profile route,
                          #   /api/profile, which WHG calls beside /api/signature; its WO-01..10a files stayed in docs/design/dashboard/
                          #   because code paths point there, see _INDEX.md), regionality/ (registry + GEDA, interim stop
                          #   2026-11-14; `reg_`-prefixed files; scripts/notebooks/tests use a `regionality/` subfolder).
                          #   Work lives on `v1`.
docs/design/             #   clone of the private repo edop_design (ignored here): design docs, the deferred items register, the Dashboard cheat sheet
docs/design/demo/        #   sandbox_v3 line specs + demo design notes (in edop_design)
docs/edop/pageload_explorer.txt  # per-page pseudocode reference (gitignored) — Explorer done,
                          #   Sandbox/Workbench to follow; consult before re-deriving page behavior
docs/edop/routes_audit.txt       # every live /api route classified by template/JS caller (gitignored);
                          #   generated by scripts/edop/routes_audit.py — regenerate after any route add/remove/rename
scripts/edop/            # Data pipelines, ESDA, Explorer asset generation
scripts/edop/areas/      # Areas engine — engine.py is the primary artifact; source_registry.py reads the source registry YAML
tests/regionality/       # registry, GEDA and signature-baseline tests; baseline_reference/ holds the 16 gzipped reference payloads
notebooks/edop/explore/  # CHAR phase EDA notebooks
notebooks/edop/spatial/  # CHAR phase ESDA notebooks
notebooks/edop/areas/    # Areas phase notebooks (research record; frozen)
notebooks/edop/surface/  # Surface phase notebooks (frozen)
notebooks/edop/demo/     # Demo phase notebooks
notebooks/edop/dashboard/ # Dashboard phase notebooks (WO-02 statement inventory)
output/edop/areas/       # Areas output (gitignored)
output/edop/surface/     # Surface output (gitignored)
output/edop/demo/        # Demo output (gitignored)
logs/                    # session_log_YYYYMMDD.md, exploration_log.md, esda_findings.md
logs/2026_jan-may/       # Archived earlier session logs
metadata/                # gitignored
```

---

## The sandbox pages

**Routing note:** as of the
2026-08-03 reorg, `/sandbox` is the canonical route for `sandbox.html` (old
`/sandbox/lookup3` still works too); `/explorer` is the canonical route for `explorer.html`
(old `/sandbox/explorer` still works too); `/sandbox/lookup` now 301-redirects to `/sandbox`, and
the old Phase 1 Lookup page (renamed `sandbox_v03.html` on 2026-08-15, described below) is fully
retired — no route renders it. `/workbench` is the third canonical route (`workbench.html`,
formerly `cdop_pilot.html` — renamed 2026-08-05); `/cdop` and `/cdop_tests`, which used to serve
it, were dropped outright rather than redirected.

### `/sandbox` (canonical) / `/sandbox/lookup3` — Demo surface (active)
`app/templates/sandbox.html` — Demo phase product; current focus. (Renamed from
`sandbox_v3.html` on 2026-08-15 — the `_v3` distinction stopped meaning anything once the old
Phase 1 page was renamed out of the way; see the Lookup entry below.)

Two-tab surface: **Settlements** (WHG place lookup, or a pasted gazetteer identifier
[`whg:`/`wd:`/`pl:`/`gn:`/`tgn:`] — see `logs/session_log_2026091{0,1}.md` — → scope →
BasinATLAS/LMR/HYDE choropleth + signature) and **Polities** (search → slice slider + VCR →
choropleth + signature).

- AWMC historical terrain basemap; HydroRIVERS PMTiles base layer (`app/static/sandbox/`; gitignored)
- Layer control (top-right over map); rivers toggleable
- L06/L08 level toggle; basin fill transparent (choropleth shows through)
- White-cased charcoal basin outlines; polity slice year overlay (top-left map corner)
- 4 placed settlement examples (Timbuktu, Rome, Kaifeng, Santa Fe) + 6 polity examples
- Line spec reference: `docs/design/demo/sandbox_v3_line_specs.md`

### `/sandbox/lookup` — Lookup (retired)
`app/templates/sandbox_v03.html` (renamed from `sandbox.html` on 2026-08-15) — Phase 1 product; was
the primary researcher tool, superseded by `sandbox.html` (formerly `sandbox_v3.html`). File remains
in the repo, unreferenced by any route once deployed.

WHG place lookup → basin assignment → neighborhood map → Band A–T signature.
- Level 08/06 toggle; s/u/Δ toggle; Band T temporal charts (PDSI/Temp/Precip + eVolv2k)
- Analysis α tab: water provenance, s/u divergence, scale mismatch alert
- Ecoregion → Wikipedia modal; LLM narrative button
- Examples: Timbuktu 1100–1200, Rome 0–300, Kaifeng 1000–1100

Key design doc: `docs/design/scenarios.md` — historical reference for this retired page.

### `/explorer` (canonical) / `/sandbox/explorer` — Explorer
`app/templates/explorer.html` — Phase 2 product; visual CHAR exhibit.

MapLibre GL JS choropleth. L6/L8 Level toggle wired 2026-08-07 (`basin06.pmtiles`, 16,397 basins /
`basin08.pmtiles`, 190,675 basins — both registered on the Global map and all 6 Regions sub-maps);
previously a dead control, values API already supported `level=8` but paint was hardcoded to L6.
Three tabs:

**Global** — world choropleth; Bands A–T accordion; histogram; LISA;
Band T (LMR 5-period / HYDE 4-var 3-view / eVolv2k timeline).

**Regions** — 6-panel synchronized choropleth: East Asia, South Asia, Southwest Asia,
Mediterranean & N. Africa, Mesoamerica, Pacific Northwest. Band T fully supported
(LMR with country overlay, HYDE raster). Controls strip persists across tabs.

**Compare** — provisionally complete.

### Explorer architecture decisions (do not revisit)
- **PMTiles + flat values API**: geometry served once per level from `basin06.pmtiles`/`basin08.pmtiles`;
  `/api/explorer/values` returns `{hybas_id: value}` dict only (~0.3 MB L6 / ~3 MB L8, no geometry).
  Sub-second variable loads. Do not suggest GeoJSON caching — explicitly rejected.
- **Color scheme**: warm/dry = red, cold/wet = blue throughout. Temperature diverging
  uses `1 - t`; aridity + precipitation RDBU sequential (low = red); LMR PDSI/precip
  use `t`; LMR temperature anomaly uses `1 - t`.
- **Gitignored static assets** (must rsync to server, never git):
  `basin06.pmtiles`, `basin08.pmtiles`, `lmr_notches.geojson`, `countries_110m.geojson`,
  `hyde_tiles/`, `lisa_classifications.parquet`

### `/workbench` (canonical) — Workbench
`app/templates/workbench.html` — formerly `cdop_pilot.html` (CDOP Pilot/CITYKIN product; renamed
2026-08-05, see Open/deferred items below). Third full peer of Sandbox/Explorer in the app's
header nav; EDOP↔CDOP environment/culture correspondence testing. A map and environmental-profile
panel stay visible on the right across all three tabs; results are necessary-not-sufficient
evidence, not causal claims. Three tabs:

**Societies** — 1,291 D-PLACE societies. Two queries, deliberately asymmetric: **Dominant
subsistence (EA042)** offers a confirmatory **Climate envelope** scatter (has a named theoretical
hook, default view as of 2026-08-10) or *Ecoregions by realm*; **High gods (EA034)** offers an
exploratory **Environment scan** (no hook to confirm against; default view as of 2026-08-10) or
*Ecoregions by realm*. Environment scan is per-society **strip plots** as of 2026-08-10 (WO4
EA045) — one tick per society at its own percentile position, not the earlier mean-position meter
bars. Composition donut (Glottolog-resolved family names), hover-linked to map, scatter, and the
strip plots.

**Isolates** — a third, live EA034 result type (`isolates` branch merged to `docsv4` 2026-08-11):
named societies with no close ancestral/geographic/environmental neighbor sharing the same trait
value, ranked three ways (plus an opt-in worst-of-three) rather than characterized in aggregate.
See `logs/session_log_20260810.md` for the full design discussion.

**Ecoregions** — OneEarth Bioregions drill-down (14 realms → 53 subrealms → 185 bioregions → 847
ecoregions), Wikipedia summary + OneEarth link per ecoregion. Mostly a reference browser feeding
the Societies tab's "Ecoregions by realm" view, not a correspondence test of its own — whether it
belongs on this page at all is still an open question (Karl's own note, `docs/_TODO.md`).

**WH Cities** — 258 World Heritage Cities (OVPM), 254 basin-assigned. Two dropdowns, three actually
different mechanisms (not one shared method — see `docsite/similarity.md`): **Similar (env)** —
Precipitation/Temperature "regime" (older composite-distance, not conjunction like Sandbox) and
Terrain regime (gate+rank hybrid, live external elevation-grid fetch); **Similar (semantic)** —
Wikipedia-discourse text similarity by band (Composite/Environment/History/Culture/Modern).

Full mechanics for all three tabs (verified against the live templates, not just described):
`docsite/workbench/overview.md`.

---

## Key endpoints

Full public + internal endpoint reference: `docsite/api.md` (master, generated by
`scripts/edop/docsite/generate_api_guide.py` from live route signatures + docstrings — edit
those, not the .md directly; served at `/docs/api/`). Swagger UI is at `/api/schema` (moved
there from `/docs` on 2026-08-04 to free that route for MkDocs).

---

## Database

- **Host**: local dev on `.env` (PGPORT 5432); production PostgreSQL 17/PostGIS on server
- Three active schemas: public, gaz, and temporal
- `public.basin06`: 16,397 L6 sub-basins — **verbatim BasinATLAS extraction**: `hybas_id`, `geom`, raw monthly scalars (`pre_mm_s01`–`pre_mm_s12`, `tmp_dc_s01`–`tmp_dc_s12`), annual summaries, and all other BasinATLAS fields. **Derived variables (`pre_concentration`, `seas_phase_offset`, `pre_peak_month`, etc.) are NOT stored here** — they are computed on-the-fly by `seasonality.py:_compute_derived()` from monthly arrays.
- `public.basin08`: 190,675 L8 sub-basins — same verbatim BasinATLAS structure as `basin06`
- `public.v_basin06_persist_rev2`, `public.v_basin08_persist_rev2`: views used by the similarity index at startup; expose `hybas_id`, `pre_mm_monthly` (array), `tmp_dc_monthly` (array, already °C — not ×10). All derived similarity variables are computed from these arrays at index-load time.
- `gaz.clio_polities`: Cliopatria polities — columns lowercase (`fromyear`, `toyear`, `name`, `geom`)
- `gaz.rivers`: HydroRIVERS v1.0 global river network — 8.5M rows; `hyriv_id`, `geom` (MultiLineString), `ord_clas` (Strahler order class 1–9); tiled to `app/static/sandbox/rivers.pmtiles` (gitignored)
- `gaz.geonames_cities`: 27,699 modern populated places (GeoNames, `fclass='P'`, population ≥ 15,000), `geometry(Point,4326)` + GiST index; loaded from `whg_staging.geonames.places_filter1` via `scripts/edop/kgreview/load_geonames_cities.py`; backs Sandbox Polities map's Cities layer (`/api/sandbox/cities`)
- `gaz.admin0`: Natural Earth country polygons, 242 rows; backs Sandbox Polities map's Countries layer (`/api/sandbox/countries`)
- schema `profile`: the profile route's store, built from the source data (`basin_facts`, `neighbours`, `flow`, `eco_shares`, `river_lengths`, `build`, `progress`; Levels 6 and 8) and `point_elevation` (saved lookups; a rebuild never empties it). Local and server.
- `temporal.hyde_cells`: 2,215,829 HYDE grid cells (~5 arc-min; the data is HYDE 3.5, labelled 3.4 in older docs); PostGIS polygon `geom`, `area_km2`, and four variable columns (`cropland`, `grazing`, `pasture`, `rangeland`) each stored as `real[]` arrays indexed by `step_idx`
- `temporal.hyde_times`: 128 rows mapping `step_idx` → `year_ce` (−10000 to 2025); join to get year-specific HYDE values
- `temporal.hyde_basin0{6,8}_steps`: precomputed per-basin HYDE fractions by `step_idx` (`hybas_id`, `step_idx`, `{cropland,grazing,pasture,rangeland}_frac`; L6 ~2.1M rows, L8 ~24.3M / 2.3 GB). Built in notebooks (wo18/wo22), **not** a script. The **only** backing for the HYDE basin choropleth (`/api/hyde/values`) — `hyde_cells`/`hyde_times` are the point-lookup path. (Missed in the v0.4 migration; loaded to prod 2026-09-09.) `_weights` sibling tables are notebook build artifacts, no app consumer.
- `temporal.lmr_climate`: 16,380 LMR v2.1 grid points at 2°×2°; PostGIS point `geom`; `pdsi`, `air`, `prate` stored as `real[]` arrays of length 2001 (years 0 to 2000 CE; year Y is at array position Y + 1)
- `temporal.evolv2k_v4`: eVolv2k v4 volcanic forcing rows by `year_ad`; columns `vssi_tg`, `so4_grl`, `so4_ant`, `lat`, `location`
- `temporal.geda_climate`: 28,970 GEDA cells (0.5°, Eurasia; loader `scripts/edop/regionality/load_geda.py`): `scpdsi` as `real[]` of 1,021 June–August scPDSI z-scores (1000–2020 CE; array position = year − 999), `geom` (cell centre), `cell_geom` (cell box, the footprint test), `area_km2`. Local and server (loaded for the v1 alpha).
- `temporal.lbda_climate`: 3,277 LBDA v3 cells (0.5°, contiguous US; loader `scripts/edop/regionality/load_lbda.py`): `pmdi` as `real[]` of 2,026 June–August PMDI values (years 0–2025 CE; position year + 1; NULL before the cell's `first_year`; cells with data grow from 722 in year 0 to all by 1473), `first_year`, `geom`, `cell_geom`, `area_km2`. Local and server (loaded for the v1 alpha).
- Temperature fields (`tmp_dc_*`): stored as °C × 10 — always divide by 10 for display
- PostGIS geometries: pass as WKT via `ST_GeomFromText()`, not EWKB hex (psycopg3 endian issue)
- BasinATLAS NoData sentinel: `−9999` — mask before any analysis

### How runtime data reaches the app (source map)

| Source | Serves | Read by |
|---|---|---|
| **Base tables** `basin06`/`basin08` (direct SQL) | raw stored BasinATLAS columns + `geom` + point resolution | `routes.py` only — Explorer choropleths (`/explorer/values`, `/explorer/categorical`), `_resolve_basin`, basin-preview |
| **Persist views** `v_basin0{6,8}_persist_rev2` | monthly **arrays** `pre_mm_monthly`/`tmp_dc_monthly` (°C, not ×10) — the **only** path to the twelve-month curves; base tables have only the 12 separate `×10` scalar columns | `signature.py`, `seasonality.py`, `context.py`, `climate_classes.py` |
| **In-memory indices** built at startup (`main.py` lifespan) from the persist views | similarity + conjunction + context instruments; numpy per request | `seasonality.py`, `context.py` |
| **Parquet** (read once → cached in a module global) | large precomputed analysis **cubes** only | LISA (`output/edop/esda/lisa_classifications.parquet`, 107 MB) via `routes.py` |
| **PMTiles** (static, client-rendered) | geometry | templates (`basin06/08.pmtiles`, `rivers.pmtiles`) |

**Rule of thumb:** anything needing the monthly curves or a derived field goes through the **persist views** (never the base tables). Base tables give raw columns + geometry. Parquet is reserved for large cubes (LISA); small per-basin derived results belong in an **in-memory startup index** (the similarity/context family) or a DB table, not a loose parquet.

---

## Deployment

Deploy runbook (local dev command, server topology, deploy sequence) is a skill —
`.claude/skills/deploy/SKILL.md` — loaded on invocation rather than every session.
Canonical detail (rsync asset list, DB-change pattern, perf config)
is `MAINTAIN_DEPLOY.md` (gitignored). Short version: prod tracks `main` since 2026-09-09 —
deploy is `git pull --ff-only origin main` + `sudo systemctl restart edops-v4` on the box
(service `edops-v4` :8004, tree `/var/www/edops-v4`, venv `cedop-v4`), then purge the `/api/`
nginx cache and run `./smoke_test.sh`. Before deploying code that serves GEDA, load `temporal.geda_climate` to the
server database; without it every Band T request fails.

---

## Notebook conventions

Standing rules for every notebook live in `notebooks/CLAUDE.md` — loads automatically when
working under `notebooks/`. Consult it before writing or editing any cell.

---

## Testing

```bash
uvicorn app.main:app --reload      # local dev server, http://localhost:8000 (activate the `cedop` venv first)
curl http://localhost:8000/api/health
curl "http://localhost:8000/api/signature?scope=basin&lat=16.8167&lon=-2.9833"  # Timbuktu
python -m pytest tests/                        # full suite (app + engine)
python -m pytest tests/engine/                 # engine contract tests only
python -m pytest tests/ --ignore=tests/engine/ # app tests only
python -m pytest tests/ -m engine              # one area; markers are set by path in tests/conftest.py
python -m pytest tests/ -m "not ui"            # everything except the Playwright browser tests
```

Area markers: `engine`, `ui` (Playwright), `sandbox`, `cdop`, `regionality` (incl. the signature regression baseline), `dashboard`, `lbda` (`tests/lbda`, run alone with `pytest -m lbda`), `whg`, `live`, `api` (the remaining `tests/test_*.py`). Full suite only at a merge gate (last run 2026-12-21, on `v1` before the WO-08b merge: 1156 passed, 62 skipped, 3 Dashboard browser timeouts that pass alone, `edops` #6; about 13 minutes; the skips are the live-server tests). Between gates, re-check failed tests on their own rather than re-running the whole suite. The signature regression baseline (`tests/regionality/baseline.py`, `baseline_reference/`) allows added fields and fails on changed or removed ones; re-capture only at a stage boundary with Karl's approval (`scripts/edop/regionality/capture_baseline.py --force`). Tests need the local database, including `temporal.geda_climate`. The Dashboard's browser tests (`tests/dashboard/test_*_ui.py`, marked `ui`) start the app on port 8766 and add rows to the local `public.query_log`; the Dashboard's tests are in `tests/dashboard/`.

**Zero-tolerance rule: no FAILs, no unexplained warnings, ever.**
- A failing test is either fixed immediately or deleted with an explanation of why it no longer applies.
- A warning is either resolved or explicitly suppressed with a comment explaining why it is safe to ignore.
- Never explain away a failure and move on — the longer a known failure rides, the harder it is to unravel.
- Engine tests go in `tests/engine/test_engine_contract.py`. They test contracts and invariants, never frozen notebook TSV values. When an algorithmic improvement changes output, update the contract (or confirm it still holds) in the same commit.

`tests/test_live_server.py` runs smoke tests against the production server — skipped unless
`EDOPS_LIVE_URL` is set. Run after each deployment:

```bash (run as ./smoke_test.sh)
EDOPS_LIVE_URL=https://edops.computingplace.org python -m pytest tests/test_live_server.py -v
```

---

## Key design documents
documentation/ folder holds current master versions of public project docs (public on repo)
docs/ holds work orders (WOs) and related findings in phase subdirs, misc TODOs to date (gitignored)
docsite/ is the mkdocs content source
site/ holds mkdocs generated/published markup

| Doc                                             | Purpose                                                                                                          |
|-------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| `documentation/EDOP_summary_v04.md`             | Current project summary (v0.4, September 2026)                                                                   |
| `documentation/EDOPS_variable_catalog_v0.4.tsv` | Variable reference; loaded at startup by `signature.py` and `routes.py` — canonical copy, single source of truth. The v0.3 frozen snapshot (what's actually deployed in production, recovered from the live server 2026-08-06; not read by any code) moved to `documentation/drafts/EDOPS_variable_catalog_v0.3.tsv` (gitignored) 2026-09-09. |
| `documentation/EDOPS_esda_findings.md`          | ESDA findings (BV.1–BVR.7, CAT.1–8, etc.)                                                                        |
| `documentation/EDOPS_eda_findings.md`           | EDA findings (F1.1–F11.6)                                                                                        |
| `docs/edop/prospectus_20260505.md`              | Initial research direction doc (superseded by project summary)                                                   |
| `docs/design/scenarios.md`                      | User profiles + scenarios — read before Lookup UI work                                                           |
| `documentation/edops_schema_basin.json`         | `/api/signature?scope=basin` schema, Timbuktu example values (2026-09-14, replaces the old single `edops_schema.json`) |
| `documentation/edops_schema_area.json`          | `/api/signature?scope=area` schema, real bbox example — an entirely different shape (`variables`, not `signature_bands`) |
| `documentation/EDOPS_source_registry.yaml`      | Source registry: one entry per data source (what the code selects, and what describes it: citation, licence); read by `scripts/edop/areas/source_registry.py`; the only copy |
| `docs/edop/_v1/regionality/`                    | Regionality WO specs, results and summaries (`reg_` prefix); `reg_post-wo05-cc.md` is the status note after WO-05 |
| `docs/edop/_v1/dashboard/`                      | Dashboard brief, WO specs, results and summaries (`dash_` prefix); `pre-design_notes_cc.md` is the brief, `dash_wo10_summary.md` the latest work order |

---

## Open / deferred items

Cross-phase deferred items → `docs/design/deferred_items_register.md`.

Standing cross-phase notes:
- **Cliopatria viewer** (`/polities`) — live but eyes-only for ISHI; Phase 4 precursor
- **`/wh-sites` and `/similar` are now orphaned** (2026-08-05) — previously "not dead" because
  `workbench.html` called them, but that page has been archived to `xarchive/` (gitignored, not
  deleted) as part of the Workbench-name untangling below. Nothing live calls them now; worth a
  removal pass when convenient, not urgent.
- **The two-things-named-Workbench collision is resolved** (2026-08-05) — the old `workbench.html`
  (dev/test harness: Main lookup, Basins, Ecoregions, Societies, WH Cities, WH Sites tabs) is
  archived to `xarchive/workbench.html`. `cdop_pilot.html` was renamed to `workbench.html` and now
  owns the `/workbench` route and the `active_page = "workbench"` identifier; `/cdop` and
  `/cdop_tests` were dropped outright (v0.4 isn't deployed, no compat redirects needed). The
  nav pill now reads **Workbench** (settled 2026-08-05 — Karl's reasoning: the page keeps the
  Ecoregions drill-down, which isn't strictly a CDOP integration, so a generic name fits better
  than "EDOP <> CDOP"). The page `<h4>` title (`page_title`, currently `"EDOP <> CDOP workbench"`)
  wasn't part of this ask and is still open. The `workbench.computingplace.org` subdomain still
  needs an nginx-level redirect
  to `edops.computingplace.org/workbench` at deploy time — that's a manual step Karl runs on the
  server, not tracked in this repo.
- **`/whc-*` routes are not orphaned** — `/api/whc-similar-terrain` is live (CITYKIN WO1a). Resolved
  2026-08-08 (was previously an open question here): `/api/whc-similar-env-lens` was never replaced —
  it's still the live path behind WH Cities' precip/temp "regime" dropdown, and is a genuinely
  different, older mechanism (composite-distance `LENS_REGISTRY`) than Sandbox's conjunction-based
  regime lenses despite the shared naming. Full breakdown: `docsite/similarity.md`.
- **Deprecated route** — `/api/seasonality/similar` is a backward-compat wrapper for `climate.phase`; marked `# DEPRECATED` in routes.py. Permanently pinned to `mode='topn'` (WO7b). New callers use `/api/similarity?lens=climate.phase`. No active callers in sandbox.html; remove when convenient.
- **CHAR open design questions** (F8.5, F8.6, F9.6, F11.4, F11.6) — held pending expert review
