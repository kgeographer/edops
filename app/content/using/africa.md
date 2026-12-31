# African Regions

## The question

Do the pre-colonial African regions proposed by Lovejoy et al. (2021) reflect environmental differences, and how do they relate to cultural traits of the societies within them?

## Background and goals

{figure 01 right: The Lovejoy subregions as published in WHG}
Lovejoy et al. (2021) define six broad regions and 34 subregions of pre-colonial Africa as a controlled vocabulary for linking open-source historical data. A region has been defined as an area or division with definable characteristics but not always fixed boundaries; for Lovejoy et al., regions serve as "data containers or 'buckets'" into which information can be allocated for classification, aggregation and linking (p. 11). The article gives a description and rationale for each region, drawing on three kinds of evidence: historical economic activity (slave-trade infrastructure, states), physical geography (rivers, lakes, mountains, coastlines), and peoples (ethnonyms and language). The regions are presented in a [web map](https://africanregions.org/) and published as a [dataset in World Historical Gazetteer](https://whgazetteer.org/datasets/1155/places).
The African Regions demonstrator, built for EDOPS v0.4 and [carried into v1](/demonstrators/africa), shows how EDOPS signatures can bring measured environmental dimensions into regionalization work, alongside the kinds of evidence the article already uses. It is not a critique of Lovejoy et al.; it places the article's own descriptions beside environmental values for the same areas, and beside the societies recorded within them in [D-PLACE](https://d-place.org).

## Steps

The figures follow one region, the Rainforest subregion of West Central Africa, and one society within it, the Banda.

1. **Select a region.** Selecting a region on the map opens its passage from the article, verbatim and with page numbers.

   {figure 02: The Rainforest subregion selected, its passage from the article open}

2. **Paint a variable.** Any of eight environmental variables can be painted across the whole continent, basin by basin, at Level 8 (48,002 basins in Africa) or Level 6: maximum elevation, slope, mean annual discharge, potential natural vegetation, clay content, flow distance to the sea, aridity (precipitation over potential evapotranspiration) and annual precipitation. Colors run over a fixed range (the 10th to 90th percentile of all values), so maps of the same variable can be compared. A rivers layer can be added. The article's prose can then be read against the values inside the region: where a passage names a river, a highland or a desert edge, the painted map shows how that feature appears in the data.

   {figures 03a=Annual mean discharge, with rivers 03b=Aridity: The Rainforest subregion, two variables}

3. **Read the region's signature.** Region signature opens a signature for the whole region. A distinctiveness readout shows where the region's values sit among the 34 regions, for each variable. Badges mark how its values are spread within the region: concentrated, spread, or split.

   {figure 04: The Rainforest subregion's signature: distinctiveness and spread}

4. **Add the societies.** The D-PLACE societies can be shown as a map layer, over any painted variable. Selecting a society shows its values for two traits, dominant subsistence (EA042) and high gods (EA034), with a link to its full D-PLACE record. A magnifier beside each value highlights every society on the continent holding that value. The Banda, in the Rainforest subregion, practice extensive agriculture, and their high god is coded otiose.

   {figures 05a=The Banda selected: extensive agriculture; high gods otiose 05b=Every society coded otiose (a high god exists but takes no part in human affairs): The Banda, and where else their high-gods value occurs}

### A question one reading raised

One reading of the demonstrator, with aridity painted and the societies shown, raised a question. A pattern stands out: societies whose high gods are coded "Active, supporting morality" are common across the Sahel and scarce south of it, and the aridity map changes sharply along much the same line. The demonstrator shows the correspondence; it does not explain it. It does prompt further questions. Does the line follow earlier trade routes across and along the Sahara? Does it follow the spread of Islam, which traveled with that trade? And were both limited in turn by the forest zone to the south, where the tsetse fly made it hard to keep horses and cattle? Answering these would begin with the historical literature on that boundary, which this page does not attempt. They are included as an example of what the tool is for: putting environmental data beside other evidence can raise questions that were not asked at the start.

{figure 06: The Sahel: aridity painted, with societies holding "Active, supporting morality" highlighted}

## What it suggests, and what it can't

**What it shows.** The demonstrator puts three kinds of information side by side for each region: the article's description, measured environmental values for the basins within it, and the societies recorded there. Where the article names physical features, the painted variables show how those features register in the data; the region signature shows how distinct the region is from the others on each variable, and whether its values hold together or divide within it. The demonstrator makes no judgment about the Lovejoy regions, and does not measure how far the article's environmental statements correspond to the values; it makes that comparison possible for a reader.

**Reading it with the data's limits in mind.**

- The environmental values describe recent conditions (late-20th-century climate averages and land cover). The slave trade that shaped much of the regionalization took place centuries earlier, and D-PLACE describes societies as recorded mostly between 1850 and 1940.
- The mainland region boundaries are schematic, drawn to within about 15 to 58 km, so basins along a boundary may be assigned to the neighboring region.
- Painted colors are values for individual basins, not summaries of a region; the region signature is the summary.
- D-PLACE's uneven coverage of environments, described on the [Societies page](/using/societies), applies here as well.

These are pilot explorations: the demonstrator exposes correspondences for a reader to examine, and draws no conclusions of its own.

## Try it

Open the [African Regions demonstrator](/demonstrators/africa) and:

1. Select a region and read its passage.
2. Paint a variable the passage mentions, and turn on rivers.
3. Open Region signature to see how the region compares with the others.
4. Show the societies, select one, and use the magnifier to see where else its values occur.

The [Societies demonstrator](/demonstrators/societies) takes the same D-PLACE traits across the world.

**Where the data comes from.** The painted values and the region signatures are EDOPS basin values from BasinATLAS. Region passages and boundaries come from Lovejoy et al. (2021) by way of the WHG dataset; societies and their trait values come from D-PLACE.

## Sources

**Data**

- Lovejoy, H. (2022). Pre-Colonial African Subregions [Data set]. World Historical Gazetteer. [https://doi.org/10.60681/whg-dataset-1155](https://doi.org/10.60681/whg-dataset-1155)
- African Regions web map: [https://africanregions.org/](https://africanregions.org/)
- Kirby, K. R., Gray, R. D., Greenhill, S. J., Jordan, F. M., Gomes-Ng, S., Bibiko, H.-J., et al. (2016). D-PLACE: A global database of cultural, linguistic and environmental diversity. *PLoS ONE* 11(7): e0158391. [https://doi.org/10.1371/journal.pone.0158391](https://doi.org/10.1371/journal.pone.0158391)
- Linke, S., Lehner, B., Ouellet Dallaire, C., et al. (2019). Global hydro-environmental sub-basin and river reach characteristics at high spatial resolution. *Scientific Data* 6: 283. [https://doi.org/10.1038/s41597-019-0300-6](https://doi.org/10.1038/s41597-019-0300-6) (BasinATLAS)

**Literature**

- Lovejoy, H. B., Lovejoy, P. E., Hawthorne, W., Alpers, E. A., Candido, M., Hopper, M. S., Lydon, G., Kriger, C. E., & Thornton, J. (2021). Defining regions of pre-colonial Africa: A controlled vocabulary for linking open-source data in digital history projects. *History in Africa* 48: 9–34. [https://doi.org/10.1017/hia.2020.17](https://doi.org/10.1017/hia.2020.17)
