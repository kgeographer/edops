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

The honest reading: what the data fits, what it doesn't settle, and what would be needed to go further. This is where "not finished research" is made concrete.

## Try it

Where to do this yourself: the demonstrator, the Dashboard with a permalink, or the API, with the request used.

## Sources

The citations, and the datasets named.