# EDOPS v1 alpha: the profile endpoint, for WHG

5 Dec 2026, Karl Grossner (EDOPS). The API guide section (https://edopsv1a.computingplace.org/docs/api/) and the interactive schema (https://edopsv1a.computingplace.org/api/schema) have the full detail, Some sample output is at (https://edopsv1a.computingplace.org/static/profile-examples.html).

## In short

- Base URL for testing: `https://edopsv1a.computingplace.org/api` (the v1 alpha). The live 0.4 site does not have `/api/profile`.
- There is no `/whgmodal` endpoint. WHG calls two independent endpoints for a place and assembles its modal itself:
  - `/api/profile`: rule-written text about the place and its basin, plus chart data, links and sources.
  - `/api/signature`: the values, as now.
- The two can be requested at the same time.
- A profile takes about 0.3–0.5 s on the server for a new place (median 0.34 s, p90 0.49 s, measured on the server); a repeat is faster. `/api/` responses are cached for 6 hours.

## `GET /api/profile`

Parameters: `lat`, `lon` (required); `level` (6 or 8, default 6); `name` (optional); `explain` (optional, default false).

```
curl "https://edopsv1a.computingplace.org/api/profile?lat=41.72&lon=44.79&level=8"
curl "https://edopsv1a.computingplace.org/api/profile?lat=41.72&lon=44.79&name=Tbilisi"
```

What comes back (about 9 KB):

- `sections`: the profile in reading order. Each section has `id`, `title`, `text` (plain text, ready to show), `runs` (the same text in pieces, some with `href`, for showing ecoregion names as links) and `scope`: what the section mainly describes, one of `point`, `basin`, `neighbours`, `note`. The minimum use is: for each section, show `title` and `text`.
- `monthly`: the basin's monthly `precip_mm` and `temp_c` (12 values each, January first), for a climate chart.
- `links`: ecoregion pages, a Wikipedia link (may be null), and the basin's full signature.
- `sources`: `used` and `not_applied`, each source with name, version, citation and licence.
- `citation`: how to cite the profile. `generated_text: true` and `generated_by: "edops-rules"`: rules wrote the text from data; no language model is involved.
- `place`, `name_given`, `lat`, `lon`, `hybas_id`, `level_requested`, `level_served`, `level_note` (on a Level 8 request), `point_moved` (when a point just off a coast was moved to the nearest basin), `generated`, `template_version`, `store_fallback`, `store_built`.
- A point more than 5 km from every basin (open sea, Antarctica) returns 404 with `reason`, `detail`, `nearest_basin_km` and `sources`.

Notes:

- **`scope`** corresponds to your proposal's `scale`; a one-line mapping on your side. EDOPS uses "scope" throughout, as in `/api/signature?scope=...`.
- **`name`** is optional. Without it the text is name-free ("This place sits at about…"). With it, the name appears inside the text, so escape it when rendering as HTML.
- **Level 8:** a Level 8 request gets the profile of its Level 6 parent basin, with `level_served: 6` and a `level_note`. The rules were developed on Level 6 basins (about 8,000 km² on average, against about 700 at Level 8), so Level 8 text has to be read and judged before it's offered. That's planned for January. Meanwhile your Level 8 signature and the profile describe different basins (the profile's is the parent); you may want to label that, or request the signature at Level 6 as well.

## What changed in `/api/signature` for v1

- **Regional drought atlases in Band T.** GEDA (Eurasia) and LBDA (contiguous US) appear as series of their own, at the basin's scale, beside LMR, which stays a single 2° grid cell. Each has its own index, units and caveats and should not be pooled with another. Treat Band T's series as a list by source rather than as LMR's fixed fields.
- **A `sources` block** on every response, from EDOPS's source registry (the older `meta.data_sources` strings are still there).
- **Errors:** a 422's `detail` is a string; a point within 5 km of a basin but in none (just off a coast) is moved to it and returns 200 with `point_moved`; a 404 carries a `reason`, the distance to the nearest basin and `sources`.
- HYDE was mis-labeled as v3.4 - it is 3.5.

## Open questions, for when you get to them

1. **Loci and hulls.** Profiles are for a point. For a locus, a profile per member point works now. If you'd rather send a hull, EDOPS could return the Level 6 basins under it, each with its share of the hull and its own profile, members in one basin sharing a profile. Only if you need it.
2. **Your 50 km tight-locus threshold**, which you'd asked me to look at.
3. **Long Band T spans.** The API has no span limit. At Level 8, 100 years is about 31 KB and 500 years about 98 KB, so about 0.4 MB for 2,000 years. How to draw long series is yours to decide. In our GUI we will probably set a threshold with different displays for either side of it.
4. **Close homonyms.** EDOPS describes the environment of the geometry it receives; which place that is, is the gazetteer's question. From WHG v3 experience: places sharing a name close together (Polish villages, Chinese towns and the provinces named after them) are where automated matching is weakest. How does the locus recipe treat them where no shared external link exists?

## Licensing

- EDOPS's own contribution (derived values, profile text, response structure) is CC BY-NC 4.0 for the forthcoming v1 mid-Feb 2027)
- Values derived from sources under the Open Database License (BasinATLAS soil texture, OpenStreetMap river names) are available under ODbL 1.0.
- Every other source keeps its own license, listed with each response in `sources`; the profile's `citation` covers EDOPS itself.
- A detailed Licensing page is coming to the docs.
