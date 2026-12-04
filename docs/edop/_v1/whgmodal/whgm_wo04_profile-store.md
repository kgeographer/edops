# whgm WO-04: the Level 6 profile store

Draft of 4 Dec 2026, revised the same day after CC's assessment (`whgm_wo04_cc-assessment.md`). Branch `larder`, cut from `v1` (`01541dd`); `whgmodal` is not used further.

## Goal

Profiles are served from facts stored per Level 6 basin, so a first request is fast on the server. Only the point-specific facts are looked up at request time. Wording, rules and thresholds stay in the templates and the code, so changing them needs no rebuild.

## Background

- After the alpha deploy, a first profile request took about 3.2–4.2 s from Karl's machine, roughly 2.5–3.5 s of it on the server (an estimate, not measured). River lookups ran 2–5 times slower on the server; Cusco's took 1.26 s and hit the 1 s limit (`docs/edop/_deploys/whgm_alpha_deploy_results.md`).
- In WO-01's local timings, about 1.6 s of a 1.87 s median profile was the generator's two in-process calls (`/api/areas` 1.16 s, `/api/signature` 0.42 s including elevation). Stored basin facts replace them.
- WHG calls `/api/profile` and `/api/signature` for the same place.
- Design: `profile-store-design-fable.md`. Store values, not text or classifications; one table per kind of fact and per source; each keyed by level and `hybas_id` and stamped with source versions and build date.
- New sources are expected to be temporal (Band T), and the profile doesn't describe time, so the store isn't expected to change before February.
- Point elevation comes from the public OpenTopoData API, limited to 1 call per second and 1,000 a day. A store can't remove that call. Hosting EDOPS's own elevation data is a roadmap item (Karl, 4 Dec), wanted for terrain work generally.

## Items

1. **Measure first, on the server.** Time a whole profile by stage on the server itself, for the 50 WO-01 basins and the slow river cases (Cusco, Iquitos), including the elevation call on its own. Do the same on the laptop the same day. These are the "before" figures. Read-only; can start now.
2. **The tables, Level 6:**
   - basin facts: every band A–E value and global percentile the templates read, as values, plus the monthly rainfall and temperature the `monthly` block returns;
   - neighbours: adjacent pairs, shared border, bearing;
   - flow: drains into, drains from;
   - ecoregion shares;
   - rivers per basin: for each river order, the longest length inside the basin. The 1 km cutoff (`OWN_MIN_KM`) stays in code, applied at request time.

   Build them with set-wise passes, not one request at a time. Report build times and sizes, including the basin facts table, which hasn't been estimated.
3. **The route reads the store.** The store reproduces the shape of what the generator gets today from its two calls (the `fetch` hook of `build_facts`), so wording and rules are untouched. Neighbour comparisons are derived on request from basin facts joined to neighbours. Point facts stay at request time: elevation, the point's ecoregion, river distances. The current code stays as the fallback for a basin missing from the store, and the response says when it was used.
4. **Point elevation cached.** Cache each point's elevation, so a repeat request for a place doesn't spend an API call. Report the API limits as observed from the server.
5. **Same text.** For the ten samples, the 50 WO-01 basins, Level 8 requests and a moved point, with and without a name and with the river time limit off: profiles from the store match the current route word for word, except that a point elevation may differ by up to 25 m (so a different elevation answer doesn't fail the check, but a wrong figure does). List every difference found.
6. **A rebuild script** for all tables, or one table at a time, taking the level as a parameter. List where Level 06 is written into the generator (`wo04_fill`, `wo06_rings`, `wo10_profiles`), for Level 8 later; don't change it now.
7. **Measure after, on the server.** Load the new tables to the server (an addition; nothing replaced) and time profiles by stage from a separate copy of the code, on the same points as item 1. The alpha service stays as deployed.
8. **Register rows.** Add: OpenTopoData's limits (1 per second, 1,000 a day) as a capacity risk for WHG traffic (trigger: before WHG's v4 release); hosting EDOPS's own elevation data (roadmap); Level 06 written into the generator (trigger: Level 8 profiles).

## Provisos

- Keep it short. List anything else under "Needs attention" in one line each.
- No wording or rule changes.
- Store values, not classifications ("values, not verdicts").
- Build locally, then dump and load to the server, as on 4 Dec. The deploy itself is Karl's and CC's.
- Fix A (a river timeout not recognised when the cancel lands inside a GEOS calculation) and the 2 s river limit go in separately, before this work order.

## Deliverables and gate

- `whgm_wo04_summary.md`, one page. `whgm_wo04_results.md`, with before and after stage timings from the server, build times and sizes, and the text check with every difference.
- Tests for reading from the store, the fallback, the elevation cache and the rebuild script.

Gate: Karl reads the before and after figures from the server and the text check, and decides whether the store goes to the alpha.
