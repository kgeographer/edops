# EDOPS `/api/profile` for WHG: handoff (12 Dec 2026)

Context for a new conversation that covers only the WHG profile deliverable and the next reply to Stephen. The other threads (licensing, the v1 plan, the Using EDOPS narratives, the writing list) belong elsewhere; one line on terms appears below because it touches WHG.

Repo: `/Users/karlg/Documents/repos/_edops`. Karl merges and deploys.

## What was built

- A public `GET /api/profile` sits beside `/api/signature`. This was chosen over a dedicated `/whgmodal` endpoint after reading Stephen's payload proposal (WHG repo `developer/edops-whgmodal-payload-proposal.md`), his adapter `api/edops_whgmodal.py` and his client `api/edop_client.py`.
- **Parameters:** `lat`, `lon`, `level` (6 or 8; Level 8 is served from its Level 6 parent for now), optional `name` (otherwise the text is name-free, using `.noname` template keys), `explain`.
- **Response:**
  - `sections`, each with `id`, `title`, `text`, `runs` and `scope` (point, basin, neighbours or note).
  - `monthly`, `links`, `sources` (`used` and `not_applied`, with reasons), `citation`, `generated_text`, `generated_by: "edops-rules"`.
  - `level_requested`, `level_served`, `level_note`, `point_moved` (points within 5 km of a basin are snapped to it), `store_fallback`, `store_built`.
  - A 404 `no_basin` with a reason, `nearest_basin_km` and sources.
- **River lookup:** 2 s timeout. On timeout, `hydrorivers_v1` goes to `not_applied` with reason "timeout", and the response is cached for 5 minutes.
- **Performance, via the Level 6 profile store** (schema `profile`, branch `larder`; tables basin_facts, neighbours, flow, eco_shares, river_lengths, build, point_elevation; "values, not verdicts"):
  - On the server, the first request went from 2.62 s to a 0.34 s median (p90 0.49 s).
  - The build takes about 41 minutes; the store is about 100 MB.
  - nginx caches `/api/` for 6 h.
- **Templates:** `docs/design/dashboard/profile_templates.md` v25, with frozen copies of v23 and v24. Framing A: the Setting section describes the place, the other sections describe the basin. Ruth and Palak review the profile content; the shape is Karl's and Stephen's to settle.
- **Work orders and results** are in `docs/edop/_v1/whgmodal/` (`whgm_wo01` through `wo04`, plus CC's summaries and results).

## What went to Stephen

- Karl's email plus `edops_profile_explainer.md`, sent early December.
- Stephen integrated it immediately on a WHG dev/beta site and came back with questions. Karl deferred replying until after travel.

## His open questions and the suggested answers (not yet sent)

These are from notes, not Stephen's own wording; add his latest message verbatim.

1. **Tight loci.** Suggest one profile per member, deduplicated by `hybas_id`, rather than one blended area profile. This keeps heterogeneity visible.
2. **His 50 km threshold** (tight locus means one area signature; otherwise up to 8 per-member basin calls). Suggest grouping by basin instead of by distance.
3. **Homonyms** (his WHG issue #375). EDOPS responds to a geometry. Give it a point, one thing happens; give it an area, something else is done. Line for the API guide: "EDOPS describes the environment of the coordinates or area it receives; it does not determine which place they represent." Possibly add Karl's experience with close homonyms (Poland; Chinese towns and provinces sharing names) as a question about how the locus recipe treats them.

## Other points collected for the reply

These are in `whgmodal_reply-to-stephen_draft.md`, section "Points for the next message".

- **Long Band T spans.** `band_t_years` clamps only to 0–1998, so a long-attested place requests about 2,000 years. That is roughly 0.4 MB (extrapolated from 98 KB for 500 years at Level 8), and time barely changes with span. EDOPS returns what is asked; how WHG draws it is Stephen's to manage. Longer series belong in the planned Time series tool.
- **Design provenance, said openly.** The route was designed from his proposal and a short, uninvited look at his code. The implementation is his; anything offered about it is a suggestion.
- **Terms.** CC BY-NC 4.0 for EDOPS's own layer, with an ODbL exception for some BasinATLAS columns (soil S01–S04, road density A05) and OSM river names. The draft licensing page is `docsite/licensing.md`.

## Background

`whg_v4_loci_notes.md`. In WHG v4 a place is one gazetteer's set of attestations; a locus is a cluster of places defined by a search recipe and sent as a hull. The candidate approach is per-basin results, which WHG shows one by one or side by side.

## Not yet done

- Profiles computed at Level 8 (a Stretch item).
- The Dashboard Profile tab still says "a few places so far" (a fix for CC).

## Next

Karl shares screenshots of Stephen's implementation and his latest message; draft the reply.
