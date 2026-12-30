# Societies and Environment

## The question
How far do environmental variables correspond with two cultural traits recorded in [D-PLACE](https://d-place.org) (Database of Places, Language, Culture and Environment) for about 1,300 societies: belief in high gods, and dominant mode of subsistence?

## Background and goals
The Societies panel developed for v0.4 and [replicated here](/demonstrators/societies) was undertaken as a preliminary stab at exploring correspondences between environmental settings and any number of cultural practices. D-PLACE is a reputable anthropological resource, with a wide range of variables and good - if necessarily imperfect - global spread. This experiment needed only a couple of trait variables. "Dominant subsistence" (EA042) was chosen as one that could provide some instrument validation, as it would likely show several obvious close correspondences, e.g. water and fishing; open grasslands and pastoralism. "High gods" (EA034) was chosen as a relatively far-fetched probe, to see what if anything surfaced when linking the range of beliefs to societies' environmental settings.

## Steps

First, the D-PLACE location data and the two variables were used to map the various society-trait value combinations. For example, of the 1,233 societies with any EA042 value, 477 are coded "Extensive agriculture"; of the 775 with any EA034 value, 198 are coded "Active, supporting morality." The maps show the spatial distribution of each group.

EDOPS signature data was pulled for each society's containing Level 08 drainage basin (the finer of the resolutions EDOPS offers, with an average area of 708 sq km). The mapped distributions were then supplemented with graphics suited to each D-PLACE variable. The two were treated differently: Dominant subsistence has an expected relationship to climate that the data can be checked against; high gods beliefs have no such expectation, so its graphics scan for patterns rather than confirm one.

### Dominant subsistence (EA042)

[![Dominant subsistence: Pastoralism, with the climate envelope](/static/images/using/societies_fig01.jpg)](/static/images/using/societies_fig01.jpg)

1. **Climate envelope.** For each value of the trait, a chart places its societies by the mean annual temperature and aridity of their basins. Fishing skews cool and wet; pastoralism warm and dry. That is hardly surprising, and that was in part the point: an expected result is a check on the underlying data before it is asked anything harder.

2. **Language family.** The climate envelope and the map can be filtered by language family. For example, 47% of societies whose dominant subsistence is pastoralism speak Afro-Asiatic languages. Many language families are tightly clustered in space (Afro-Asiatic is one), but not all (Nilotic is not). Language was introduced as a handle on Galton's problem: whether societies share a practice because they arrived at it independently (for example, in response to similar environments) or because it spread, by descent within related groups or by contact between neighbors.

3. **Ecoregions.** A listing of the top ecoregions in each geographic region, with the number of societies holding the selected value in each. Pastoralism, for example, is most prevalent in the Sahelian Acacia savanna (11 societies) and the South Sahara desert (8).

### High gods (EA034)

[![High gods: Active, supporting morality, with the environment scan](/static/images/using/societies_fig02.jpg)](/static/images/using/societies_fig02.jpg)

1. **Environment scan.** For each value of the trait, the distribution of its societies along five environmental variables of their basins: aridity, temperature, seasonality (stable to seasonal), ruggedness, and landform (valley floor to ridge or peak). Only "Active, supporting morality" departs clearly from a uniform distribution: its societies tend toward arid, seasonal and, to a lesser extent, warm settings. The language family filter is available here as well.

2. **Ecoregions by realm.** The same ecoregion listing as for subsistence, grouped by biogeographic realm.

   {figure 04: Ecoregions by realm}

3. **Isolates.** Rather than characterize societies in aggregate, this view picks out individual societies that hold a trait value without an obvious reason to: no close relatives, no nearby neighbors and no environmental twins that share it. Each society is ranked three separate ways against the other societies holding the same value:
   - **Ancestral:** how rare the value is within the society's own language family; 1/28 means one of 28 members of the family in the corpus holds it.
   - **Geographic:** the distance to the nearest society of an unrelated family with the same value.
   - **Environmental:** the distance, in a five-dimensional environmental space, to the nearest society with the same value.

   An overall ranking sorts by each society's worst rank across the three, so a society that stands out on all three rises to the top. These are the cases that descent, proximity and environment together leave unexplained.

{figure 03: Isolates panel}

## What it suggests, and what it can't

**What the data fits.** The subsistence results behave as expected: fishing in cooler, wetter basins, pastoralism in warmer, drier ones. That says less about subsistence than about the instrument: basin values joined to D-PLACE locations reproduce relationships that are already well known. The high gods scan is the more interesting result. Societies coded "Active, supporting morality" are found more often in arid and seasonal settings than the other values are. Botero et al. (2014), working with the same Ethnographic Atlas data, found belief in moralizing high gods more common in harsher, less productive environments. The scan here is consistent with that finding, but it is not a test of it.

**What it doesn't settle.**

- The two traits are related to each other. Pastoralism is common in dry regions, and Botero et al. also found moralizing high gods associated with animal husbandry. So when societies with such beliefs turn up in dry settings, that may reflect how they live rather than the environment itself. Nothing on this page can tell the two apart.
- The dates don't match. D-PLACE describes societies as ethnographers recorded them, mostly between 1850 and 1940. The basin values describe recent conditions (climate averages, present-day land cover), not the environments those societies knew.
- The sample is uneven. D-PLACE has many societies in wet tropical mountains (21.6% of societies, against 5.9% of basins) and few in cold or very dry places (hyperarid desert has about a tenth of its share). Any result about dry settings rests on relatively few societies.
- Not every society is covered. 87% of the 1,291 Ethnographic Atlas societies are joined to a basin; most of the rest are on islands or coasts. And each value describes a basin of about 708 sq km, not a society's exact location.
- The language filter and the Isolates ranking show where shared descent or nearness might explain a pattern. They don't remove those explanations; they make them visible.

These are pilot explorations. The demonstrator draws no conclusions; it shows what can be looked at when environmental data and cultural data are put side by side.

## Try it

Open the [Societies demonstrator](/demonstrators/societies) and:

1. Choose a trait (Dominant subsistence or High gods) and one of its values. The map and the graphics below it update together.
2. Filter by language family to see how much of a pattern a single family accounts for.
3. Open Isolates to find the societies that hold the value with no close relative, near neighbor or environmental twin that shares it.

**Where the data comes from.** The climate values (aridity, temperature, seasonality) are taken from the EDOPS signature of each society's Level 08 basin, the same values the public API returns for that basin. The ecoregion, the terrain measures (ruggedness, landform) and the Isolates environmental ranking were computed for this demonstrator from each society's own location. Trait codes, coordinates and language families come from D-PLACE.

## Sources

**Data**

- Kirby, K. R., Gray, R. D., Greenhill, S. J., Jordan, F. M., Gomes-Ng, S., Bibiko, H.-J., et al. (2016). D-PLACE: A global database of cultural, linguistic and environmental diversity. *PLoS ONE* 11(7): e0158391. [https://doi.org/10.1371/journal.pone.0158391](https://doi.org/10.1371/journal.pone.0158391)
- Murdock, G. P., Textor, R., Barry, H., III, White, D. R., Gray, J. P., & Divale, W. T. (2025). D-PLACE dataset derived from Murdock et al. 1999 "Ethnographic Atlas" (v3.2.1) [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.17602181](https://doi.org/10.5281/zenodo.17602181)
- Linke, S., Lehner, B., Ouellet Dallaire, C., et al. (2019). Global hydro-environmental sub-basin and river reach characteristics at high spatial resolution. *Scientific Data* 6: 283. [https://doi.org/10.1038/s41597-019-0300-6](https://doi.org/10.1038/s41597-019-0300-6) (BasinATLAS)
- One Earth, Bioregions framework (ecoregions and realms): [https://www.oneearth.org/bioregions/](https://www.oneearth.org/bioregions/)
- Glottolog (language families, by way of D-PLACE): [https://glottolog.org](https://glottolog.org)

**Literature**

- Botero, C. A., Gardner, B., Kirby, K. R., Bulbulia, J., Gavin, M. C., & Gray, R. D. (2014). The ecology of religious beliefs. *Proceedings of the National Academy of Sciences* 111(47): 16784–16789. [https://doi.org/10.1073/pnas.1408701111](https://doi.org/10.1073/pnas.1408701111) <span class="ph-inline">citation to check</span>
