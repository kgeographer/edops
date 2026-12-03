# Licensing

> **Draft, 3 Dec 2026.** Listed under `draft_docs` in `mkdocs.yml`: shown by `mkdocs serve`, left out of `mkdocs build`, so not published. Remove it from `draft_docs` and add it to the nav when ready. The repository is public, so this file is too: keep it to what could be published.

## Statement (draft wording, Karl to settle)

EDOPS's own contribution — its derived values, profile text and response structure — is licensed [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Two exceptions: values derived from sources under the Open Database License (BasinATLAS soil texture and organic carbon, road density if served, and OpenStreetMap river names) are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Data from third-party sources remain under their own licences, listed with each response in its `sources` block.

The code is licensed separately: _to be decided_ (see Open, below).

## Sources and their licences

To be generated from `documentation/EDOPS_source_registry.yaml` (licence, licence URL, note). Each licence name links to its plain-language page; a short summary as a tooltip.

| Source | Licence | Notes |
| --- | --- | --- |
| BasinATLAS (HydroATLAS) v1.0 | CC BY 4.0 (database as a whole) | Per-attribute licences in the BasinATLAS catalog: soil clay, silt, sand, organic carbon (S01–S04) and road density (A05) are ODbL 1.0. Several attributes are derived from originals marked "free for non-commercial use" (aridity, evapotranspiration, wetlands, natural vegetation, karst, among others); HydroATLAS releases its versions under CC BY 4.0. |
| HydroRIVERS v1.0 | HydroSHEDS licence agreement | "Freely available for scientific, educational and commercial use." Required attributions are in the agreement (HydroSHEDS technical documentation): _wording to be taken from there_. |
| RESOLVE Ecoregions 2017 | CC BY 4.0 | Dinerstein et al. 2017. |
| GEDA | CC BY 4.0 | Zenodo deposit by the authors. |
| eVolv2k v4 | CC BY 4.0 | |
| Cliopatria | CC BY 4.0 | Repo licence; Seshat's general pages say CC BY-NC-SA for Seshat data generally. |
| HYDE 3.5 | CC BY 3.0 | |
| LMR v2.1 | No licence stated | NOAA NCEI; treated as a citation request. A third-party catalog lists CC BY 4.0 (not the publisher). |
| LBDA v3 | NOAA NCEI citation request | Cite the publication, the online resource, the DOIs and the date accessed. |
| Natural Earth | Public domain | |
| OpenStreetMap | ODbL 1.0 | River names only; credited in the profile. |
| Wikidata | CC0 1.0 | River name labels. |
| OpenTopoData (Mapzen terrain) | No single licence | Composite of national elevation datasets, each with its own attribution (Tilezen attribution document). |
| Open-Meteo elevation (fallback) | CC BY 4.0 data; free API non-commercial only | Terms don't name the elevation API. Used only when OpenTopoData fails. |
| One Earth | Linked only | No content reused. |
| Wikipedia | CC BY-SA 4.0 (linked articles) | Linked only. |

## How the pieces fit (notes, for the eventual page text)

- Two layers: data passing through from sources keeps its own licence; EDOPS licenses only what it adds.
- Attribution-only licences (CC BY, CC0, public domain, NOAA citation requests) set no limit on EDOPS's licence beyond credit.
- ODbL is share-alike for databases: a public database derived from ODbL data must be offered under ODbL, and NC can't be added to it. Hence the exception for the soil columns (and any percentiles computed from them), road density and OSM names.
- Non-commercial originals behind some BasinATLAS attributes, and Open-Meteo's free API, sit comfortably with EDOPS being non-commercial.
- Not legal advice; a reading of the stated terms.

## Open

- Code licence: all rights reserved (public repository, no permission granted without asking) or PolyForm Strict 1.0.0 (non-commercial use, no changes or new works). LICENSE files for code and content to follow.
- Statement wording.
- Whether EDOPS serves road density (A05) anywhere; if not, drop it from the statement.
- HydroSHEDS attribution wording, from the licence agreement.
- Whether the Open-Meteo fallback stays (non-commercial terms) or is replaced.
