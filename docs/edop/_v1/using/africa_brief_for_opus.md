# Brief: the African Regions page

For a writing session in Opus desktop, with Karl. The goal is a first full draft of `app/content/using/africa.md`, the Using EDOPS page for the African Regions demonstrator (`/demonstrators/africa`). The page is now a placeholder.

The brief holds Karl's narrative as he wrote it, the outline CC proposed after checking that narrative against the build record, and Karl's answers to CC's questions. The outline is a starting point, not a fixed plan.

## The page

Each Using page is a short account of one study: the question, background and goals, the steps taken, then what it suggests, how to try it, and sources. African Regions is a **Demonstrator** (shown as a band on its tile and a pill beside its title), so "Try it" applies: the reader can use the applet. The Societies page (`app/content/using/societies.md`) is the model; attach it.

Figures are written as a line of their own: `{figure NN: label}` for one image, or `{figures NNa=Caption NNb=Caption: label}` for a row of small images. Until an image exists the line shows as a placeholder box, so the draft can place figures freely. Karl will retake every screenshot to match the text; the Braga slides (`docs/edop/_v1/using/african_regions_images/`) are indicative only.

## House style

- Plain Markdown. No first person in the narrative. American spelling.
- Plain, direct wording for an academic reader; no promotional tone.
- Measurement kept apart from judgment: say what was observed, then what it might mean, and mark the second as interpretation.
- Results are necessary-not-sufficient evidence of correspondence, never causal claims.
- Links off the site open in a new tab automatically; write ordinary Markdown links.

## Karl's narrative (verbatim, from `docs/design/using/regions_raw.md`)

> Existing tile blurb: "Do the pre-colonial African regions proposed by Lovejoy et al. reflect environmental differences, and how do they relate to cultural traits of the societies within them?"
>
> African Regions in the v0.4 Workbench was an applet developed to show how EDOPS signatures might be used to determine the extent to which environmental settings play a part in regionalizations. It is based on a published work by Lovejoy et al (2021), for which there is a web map presentation (https://africanregions.org/). The spatial data for the project's sub-regions has been published in World Historical Gazetteer (https://whgazetteer.org/datasets/1155/places). The article includes a description and rationale for each of the six broad regions and 34 subregions.
>
> The African Regions demonstrator is not meant as a critique of the Lovejoy et al work, rather as an illustration of how regionalizations can and should properly include environmental dimensions along with others, In this case the article text references the historical flows of slaving activity and ethnic groupings of peoples.
>
> The sub-region passages appear unmodified in the EDOPS demonstrator when one is selected on a map. Below that excerpt users can select one of eight environmental variables, and its values are rendered for the entire continent. Users can then compare the prose description with the range of values within the selected region. A rivers layer can be rendered for additional context.
>
> {figure}
>
> The societies data from D-PLACE was then integrated as an interactive map layer, providing further context: location of societies lying within a selected region are made visible. Selecting a marker for any society displays the values for two D-PLACE traits: Dominant subsistance (EA042) and High gods (EA034). Painting environmental variable values remain an option throughout. Each society is linked to the full source record published by D-PLACE.
>
> This demonstrator is a simple exploratory tool, and makes no judgment about the Lovejoy regions generally or analysis of the extent to which environmental factors in the article text correspond with measured variables.
>
> Provisos:
> - EDOPS data is late 20th century, and the slaving activity the Lovejoy regionalization occured centuries earlier.
> - ??
>
> Henry B. Lovejoy, Paul E. Lovejoy, Walter Hawthorne, Edward A. Alpers, Mariana Candido, Matthew S. Hopper, Ghislaine Lydon, Colleen Kriger, and John Thornton, "Defining Regions of Pre-Colonial Africa: A Controlled Vocabulary for Linking Open-Source Data for Digital History Projects," History in Africa 48 (2021): 1–26, https://doi.org/10.1017/hia.2020.17.

## Facts checked against the applet and its build record

From `app/templates/workbench.html` and `docs/edop/workbench/workplan_africa.md`:

- **The eight variables:** elevation maximum; slope; discharge, annual mean; potential natural vegetation; clay content; flow distance to marine outlet; aridity index (P/PET); precipitation, annual. Painted per basin at Level 8 (default, 48,002 basins in Africa) or Level 6, with a fixed color range (10th to 90th percentile).
- **Region passages:** extracted verbatim from the article, with page numbers ("From the article (pp. 17–18)").
- **Region signature ↗** (not in Karl's narrative): opens an areal signature for the whole region, with a distinctiveness readout (where the region's values sit among the 34 regions; position, not spread) and badges for how spread out a variable's values are within the region (concentrated, spread, split).
- **Society layer:** a society's EA042 and EA034 values, a link to its full D-PLACE record, and a magnifier beside each value that highlights every society holding that value.
- **Boundaries:** the mainland Lovejoy boundaries are schematic, drawn to within about 15–58 km (WO02 prerequisite check).
- **The article's terms** (Braga slide 07): a region is "an area or division with definable characteristics but not always fixed boundaries"; regions "serve as data containers or 'buckets' into which data can be allocated for the classification, aggregation, linking, and dissemination of open source information". Evidence used in its definitions: historical economic activity (slave-trade infrastructure; states), physical geography (rivers, lakes, mountains, coastlines), peoples (ethnonyms and language). Quote page numbers to be checked against the article.

## Outline (CC's, revised after Karl's answers)

**1. The question.** The tile's question, as above.

**2. Background.** Lovejoy et al. (2021): six broad regions and 34 subregions as a controlled vocabulary for linking open historical data; the web map at africanregions.org; the regions published as a WHG dataset. The article's definition of a region, the "buckets" purpose, and its three kinds of evidence (in the text, not as an image).
- *Open question (Karl):* whether to show the subregions as they appear in WHG at all. If yes: **figure 01**, the WHG dataset page with the map of subregions.

**3. Goals.** Show how EDOPS signatures can bring measured environmental dimensions into regionalization work, beside the article's other kinds of evidence. Not a critique of Lovejoy et al.

**4. Steps** (what the applet lets a reader do):
1. **Select a region.** Its passage from the article appears, verbatim.
   - **Figure:** the panel with one region selected: its outline highlighted on the map, the passage opened.
2. **Paint a variable** for the whole continent, Level 8 or Level 6, and compare the article's prose with the values inside the region; rivers can be shown.
   - **Figure row of two:** the same region with (a) a variable its passage speaks to (rivers, elevation or aridity) and rivers on, and (b) a contrasting variable. The region should be one whose prose names a physical feature, so prose and map can be compared.
3. **Read the region's signature** (Region signature ↗).
   - **Figure:** the signature window for that region, showing the distinctiveness readout and at least one spread badge.
4. **Add the D-PLACE societies.** Select one for its subsistence and high gods values and its D-PLACE link; the magnifier highlights every society holding a value.
   - **Figure row of two:** (a) a society selected inside the region, its EA042 and EA034 values shown; (b) the magnifier's result, every society holding one value across the continent.
   - Karl will choose a region whose societies have values for both traits (to be decided); ideally the same region throughout the steps.

**5. What it suggests, and what it can't.** An exploratory tool; no judgment about the regions, no measured test of the article's environmental statements. Provisos (all kept for now, for Claude and Karl to work on):
1. EDOPS climate and land cover are a late-20th-century baseline; the slave trade behind the regions was centuries earlier, and D-PLACE describes societies around 1850–1940.
2. The mainland boundaries are schematic (about 15–58 km), so basins along a boundary may fall in the wrong region.
3. Painted colors are basin values, not regional summaries; only the Region signature summarizes a region.
4. D-PLACE's sampling bias (see the Societies page) applies here too.

**6. Try it.** The demonstrator (`/demonstrators/africa`); the Societies demonstrator for the Sahel.

**7. Sources.** Lovejoy et al. 2021; the WHG dataset (https://doi.org/10.60681/whg-dataset-1155); africanregions.org; D-PLACE; BasinATLAS/HydroATLAS.

## What to hand back

A full draft of `africa.md` in Markdown, with figure lines placed and labeled by what each should show, so Karl can take the screenshots to match. Mark anything not settled (the region chosen, the WHG figure) as an inline question.
