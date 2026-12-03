# Data sources

EDOPS draws on three groups of external resources: datasets that contribute to the environmental
signature itself, sources that add to the environmental profile of a place, and the datasets and
services the platform uses for search, mapping, and correspondence testing. Full academic citations for the signature datasets are in the repo's
[detailed project summary](https://github.com/kgeographer/edops/blob/main/documentation/EDOP_summary_v04.md);
this page maintains the complete, grouped list.

EDOPS serves what these sources say, with attribution, and does not adjudicate between them. Each
signature dataset is therefore described here twice: what it is, and what it is not. The second half
matters as much as the first, and in the case of the historical datasets it is the difference
between using them well and misreading them.

Limitations arising from EDOPS itself — coverage gaps, known defects, interpretive cautions — are in
[Caveats and limits](design/caveats.md).

## Signature data

The datasets whose variables are actually part of an EDOPS signature.

### BasinATLAS

[Dataset](https://www.hydrosheds.org/hydroatlas) ·
[Article](https://doi.org/10.1038/s41597-019-0300-6)

Physiographic, hydrological, climate, and anthropogenic variables aggregated at basin scale
(Bands A–D). The core source: most of what appears in a signature comes from here.

**What to know.** Values describe a recent baseline — climate normals and contemporary land cover —
not any historical period. How far back each can reasonably be carried is what the persistence bands
encode. Every attribute is an aggregate over a basin delineated by drainage topology, so it
describes the basin rather than any particular location inside it. Some attributes are stored as
integers scaled by 10 or 100; where EDOPS displays these the scaling is given in the label, and the
[Codebook](codebook.md) entry states it for every variable.

**In the environmental profile.** BasinATLAS is also the main source of the profile (`/api/profile`):
its climate, water, land and geology, and land cover figures, and the comparisons with neighbouring
basins. The basins themselves, their outlines and which basin drains into which, are those of
[HydroBASINS](https://www.hydrosheds.org/products/hydrobasins), on which BasinATLAS is built.

### HYDE 3.4

[Dataset](https://public.yoda.uu.nl/geo/UU01/F45D44.html) ·
[Article (for v3.2; latest)](https://essd.copernicus.org/articles/9/927/2017/essd-9-927-2017.pdf)

Historical land use — cropland, pasture, grazing, rangeland — 10,000 BCE–2025 CE. Band T.

**What to know.** HYDE is an allocation model, not a record of settlement. It distributes estimated
national totals across grid cells by rules based on population density, terrain, and soil quality.
It is not built from archaeological or historical evidence about where people actually farmed, and
its developers are explicit that it should be used alongside finer-scale historical and
archaeological information rather than in place of it.

Three consequences follow, and they bear most on exactly the periods EDOPS exists to serve.

*It under-allocates to ecologically marginal locations.* The rules favour flat terrain and
high-quality soils. Terraced, irrigated, and hill-farmed systems — productive because of human
engineering rather than terrain suitability — come out systematically under-represented. Published
validation has found HYDE assigning zero cropland above 10° slope in landscapes where archaeology
shows intensive farming.

*Misplacement is paired.* Because the national total is fixed, cropland missing from one region has
been allocated to another. A region that looks too empty implies one that looks too full.

*It gets worse further back.* Allocation is driven by population estimates, which are least
constrained for early periods. Recent work finds gridded population products systematically
undercount rural population, traced to incompleteness in national censuses rather than to any
model's method. HYDE inherits that input problem, and compounds it where no census exists at all.

*Worked example.* For Northern Song China at 1000 CE, HYDE yields about 124,000 km² of cropland. An
environmental historian of the period, shown HYDE's map for that date, estimated that this is roughly
a third of the cultivated area that document-based reconstructions of the period imply — an expert
judgement, not a measured comparison. She also saw where the error falls: cultivation overestimated on
the Huang-Huai plain south of the Shandong peninsula, and underestimated around the lower Yangtze
delta, further up the Yangtze, and in Sichuan, the wet-rice and terraced regions. At that date the Song
economic centre had already shifted south and the lower Yangtze was the most productive agricultural
region in the world; HYDE puts the intensity on the northern plain instead.

*Zeros are sometimes right.* Grazing, pasture, and rangeland read zero across the pre-contact
Americas because there were no domesticated grazing animals there. That is the model working, not
missing data.

### Last Millennium Reanalysis v2.1 (LMR)

[Dataset](https://www.ncei.noaa.gov/access/paleo-search/study/27850) ·
[Article](https://doi.org/10.5194/cp-15-1251-2019)

Gridded paleoclimate reanalysis — PDSI, temperature, precipitation — 0–2000 CE (the Polities map
layer starts at 700 CE). Band T.

**What to know.** Reconstruction quality is geographically uneven: strongest for Europe and North
America, where proxy records are densest, with greater uncertainty for East Asia, South Asia, and
the Southern Hemisphere. A value is returned everywhere; the confidence behind it is not the same
everywhere.

Values are anomalies — departures from the 850–1850 CE mean of the reanalysis's model prior (CCSM4;
Tardif et al. 2019) — not the absolute conditions a person would have experienced. The Polities map
layer re-centres each cell on its own 850–1850 CE mean of the stored values, so its zero is that mean. The grid is coarse: a single cell spans a large area, and the number of
cells intersecting a query is reported alongside the values. A query smaller than one cell is
reading a regional average.

### Great Eurasian Drought Atlas (GEDA)

[Dataset](https://doi.org/10.5281/zenodo.11059894) ·
[Article](https://doi.org/10.1175/JCLI-D-23-0773.1)

*Status: returned in Band T by the Sandbox's signature and by all three scopes of `/api/signature` (`basin`, `buffer`, `area`). Not yet shown on the Sandbox page.*

Gridded reconstruction of summer (June–August) drought, the self-calibrating Palmer Drought Severity
Index (scPDSI), on a 0.5° grid for 1000–2020 CE, built from 1,869 tree-ring chronologies and one
speleothem record (Cook et al. 2024). EDOPS stores the authors' trimmed distribution: Eurasia, without
sub-Saharan Africa or anything south of the equator. It is Band T beside LMR, as a separate
product.

**What to know.** The years 1000–1989 are reconstructed from tree rings; 1990–2020 are observed
values (CRU TS 4.06 scPDSI), not reconstruction. Values are standard scores: each cell is rescaled to a
mean of 0 and a standard deviation of 1 over 1000–2020, observed years included, so a value says how
many standard deviations a summer sat from that cell's own long-run average. It is not on LMR's scale,
and a given value does not mean the same drought severity in different places. The data are summer
only, not annual.

Reliability follows the density of the tree-ring network. The authors report validation statistics
that stay broadly consistent as the network thins back in time, shown as maps; EDOPS has not yet
derived regional figures from them. The grid is coarse: a cell is about 2,000 km² at mid-latitudes, so
a large basin holds a few cells and a small one a fraction of a cell. Only the 28,970 cells with values
are stored; outside them nothing is returned, which is different from a value of zero.

**How it is returned.** For each year of the span that GEDA covers (1000–2020 CE), the signature gives
the area-weighted mean of the scores of the cells under the query area, and the distribution of the
cells' values (10th and 90th percentiles and a histogram), with the number of cells and the share of the
query area they cover. If no GEDA cell lies under the query area, as in the Americas, Africa south of the
Sahara or the Southern Hemisphere, nothing is returned and the response's `sources` block lists GEDA as
not applied (`outside_footprint`). If the cells cover under a tenth of the area, nothing is returned
(`below_coverage_floor`); from a tenth to a half, values are returned with the status `low_coverage`. A span
that ends before 1000 returns nothing (`outside_span`). Rows for 1990 onward carry a caveat marking them as
observed.

Licence: CC BY 4.0. The deposit on Zenodo is by the authors, Edward R. Cook and Benjamin I. Cook.

### Living Blended Drought Atlas (LBDA)

[Dataset](https://doi.org/10.25921/7xm8-jn36) ·
[Article](https://doi.org/10.1002/jqs.1303)

*Status: returned in Band T by the Dashboard's signature and by all three scopes of `/api/signature`. On `scope=basin` it is a compact series (the weighted mean with the 10th and 90th percentiles for each year, no histogram), as GEDA is.*

Gridded summer (June–August) drought, the Palmer Modified Drought Index (PMDI), on a 0.5° grid for the
contiguous United States, version 3, years 0 to 2025 CE (Cook et al. 2010; extended and distributed by
NOAA NCEI, which adds a year each year). It is Band T beside LMR, as a separate product, and covers
North America where GEDA covers Eurasia; the two never overlap.

**What to know.** The years 0–1899 are reconstructed from tree rings; 1900 onward are instrumental
values (calculated from NOAA's NClimGrid temperature and precipitation), not reconstruction. Values are
**not standardized**: they are in the index's own units, not standard scores, so a PMDI value is not
comparable with a GEDA value and the two should not be put on one scale. The data are summer only, not
annual.

Reliability varies by place and time. Reconstruction skill is modest and uneven (the article shows it
as maps; the data carry no per-cell measure of it). Before 1900 the reconstructed values of nearby cells
can be very similar, so the spread of cell values within a small area says little about how the climate
varied from place to place. The grid is not complete in early years: the cells that have data grow from
722 in year 0 (all west of about 106°W) to all 3,277 by 1473, so a place in the eastern United States has
no values in the first centuries. Only cells with values are stored; outside them nothing is returned,
which is different from a value of zero.

**How it is returned.** For each year of the span that LBDA covers (0–2025 CE), the signature gives the
area-weighted mean of the PMDI values of the cells under the query area and their distribution (10th and
90th percentiles and a histogram), with the number of cells and the share of the query area they cover.
Coverage is judged year by year, counting only the cells that have a value in that year: years in which
the cells cover under a tenth of the area return nothing, so a span that starts before the data is
clipped to the years that qualify, and the response's `sources` block says which years were asked for
and which were returned; from a tenth to a half, values are returned with the status `low_coverage`; and
when the early years of a span cover clearly less of the area than the later years, the `sources` entry
says so (for example, "early years cover less of the area: 150-209 at 77%, against 100% from 210 on").
A place outside the contiguous United States returns nothing and is listed as not applied
(`outside_footprint`); a span entirely after 2025 is `outside_span`. Rows for 1900 onward carry a caveat
marking them as instrumental.

Licence: NOAA NCEI asks that users cite the publication, the online resource, the dataset and
publication DOIs and the date accessed; the study page and readme state no other licence. The data are by
Gille, Morrill, Wahl, Vose and Cook.

### eVolv2k v4

[Dataset and citation](https://doi.org/10.1594/PANGAEA.971968)

Volcanic stratospheric forcing events, 491 BCE–1890 CE. Band T. The name links directly to the
dataset's own DOI, which serves as its citation.

**What to know.** Events are inferred from ice-core sulfate, primarily Greenland and Antarctica, so
what is recorded is a deposition signal rather than the eruption itself. Small eruptions fall below
detection, and the record thins going back in time.

## Environmental profile data

The profile of a place (`/api/profile`) is text written by rules from data. Beside BasinATLAS, it
draws on the sources below. Each response's `sources` block lists those that contributed to it, with
their citations and licences.

**What to know.** Some statements are about the point given (its elevation and ecoregion, and
distances from it), most are about the basin that contains it, and some compare that basin with its
neighbours. A statement appears only where the data support it. Most places get no sentence about a
river, and a river is named only when its name passes a check against a second source.

- **[RESOLVE Ecoregions 2017](https://doi.org/10.1093/biosci/bix014)** (Dinerstein et al. 2017,
  CC BY 4.0) — the ecoregion of the point, and the ecoregions that make up the basin.
- **[HydroRIVERS](https://www.hydrosheds.org/products/hydrorivers)** (Lehner and Grill 2013,
  HydroSHEDS licence) — whether a river is near the place, its size and its distance.
- **[Natural Earth](https://www.naturalearthdata.com)** (public domain) — river names, and the
  coastline for statements about the coast.
- **[OpenStreetMap](https://www.openstreetmap.org/copyright)** (© OpenStreetMap contributors,
  ODbL 1.0) — the check on a river's name: its OpenStreetMap line must pass close by.
- **[Wikidata](https://www.wikidata.org)** (CC0 1.0) — the English labels used as river names.
- **[OpenTopoData](https://www.opentopodata.org)** (Mapzen terrain; its component datasets carry their
  own [attributions](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)) — the
  elevation of the point.
- **[Open-Meteo](https://open-meteo.com)** (Copernicus GLO-90) — the elevation of the point when
  OpenTopoData does not answer. The two can differ by a few metres.
- **[One Earth](https://www.oneearth.org)** and **[Wikipedia](https://en.wikipedia.org)** — linked
  pages about an ecoregion; none of their text is reproduced in the profile.

## Platform services

Resources the Sandbox, Workbench, and Data Explorer call on, but which aren't themselves signature
variables.

- **[World Historical Gazetteer (WHG)](https://whgazetteer.org)** — place-name search and
  reconciliation for settlement lookup.
- **[HydroRIVERS](https://www.hydrosheds.org/products/hydrorivers)** — the global river network
  drawn on the Sandbox map.
- **[OpenTopoData](https://www.opentopodata.org)** — live elevation lookups (Mapzen dataset) for
  point queries and the terrain similarity lens.
- **[One Earth](https://www.oneearth.org)** — the bioregions framework behind Workbench's
  Ecoregions tab.
- **[Cliopatria polities](https://github.com/Seshat-Global-History-Databank/cliopatria)** —
  historical polity boundaries for Sandbox's Polities interface and Workbench correspondence
  testing. Cliopatria is a Seshat project dataset; a fuller linkage to the
  [Seshat: Global History Databank](https://seshat-db.com) itself is future work.
- **[D-PLACE](https://d-place.org)** — anthropological society, subsistence, and social-organization
  data for Workbench's Societies tab.
- **World Heritage Cities** — Workbench's WH Cities corpus, compiled from the member-city list of
  the **[Organisation of World Heritage Cities (OVPM)](https://www.ovpm.org)**, via Wikipedia.
- **[Ancient World Mapping Center (AWMC)](https://cawm.lib.uiowa.edu)** — the historical basemap
  tiles under Sandbox's map. If the AWMC tile service is unreachable, Sandbox
  falls back to a modern terrain basemap made from **[Natural Earth](https://www.naturalearthdata.com)** shaded relief,
  served through **[Mapbox](https://www.mapbox.com/)**.
