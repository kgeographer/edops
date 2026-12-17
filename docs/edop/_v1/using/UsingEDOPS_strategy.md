# Using EDOPS: Purpose, Framing, and Communication Strategy

**Discussion synthesis and handoff notes for Opus / Claude Code**  
**November 19, 2026**  
**Context:** EDOPS v1 development — *Using EDOPS* page

## 1. Overview

A discussion about documenting the *Using EDOPS* page led to a clarification of what this section of the application is intended to accomplish, how its individual examples should be characterized, and how the page's introductory panel might establish an appropriate interpretive framework for visitors.

The central conclusion is:

**The *Using EDOPS* page demonstrates possible uses of environmental signatures as research resources. Its examples are exploratory applications, not completed research studies or demonstrations of established scientific findings.**

The examples illustrate how EDOPS signatures can be incorporated into different kinds of geographically grounded inquiries, from enriching place descriptions to comparing environmental characteristics across regions and exploring possible associations between environmental and cultural attributes.

Their purpose is to make the capabilities and potential utility of the underlying service intelligible, not to establish the validity of particular hypotheses.

This distinction is important for the v1 release, especially in anticipation of a February 2027 meeting at the University of Pittsburgh involving researchers with expertise in environmental history, environmental science, ecology, and related disciplines.

The page should invite such researchers to imagine applications of their own, rather than inviting them to evaluate the examples principally as finished disciplinary research.

## 2. The Intellectual Origins and Purpose of EDOPS

### 2.1 Place description as the underlying concern

EDOPS (Environmental Dimensions of Place) originates in a longstanding interest in the nature of *place*, particularly place as a polysemous concept represented through geographic information systems, historical gazetteers, semantic models, and computational infrastructure.

This interest extends through several related projects:

- World Historical Gazetteer (WHG)
- Environmental Dimensions of Place (EDOPS)
- Cultural Dimensions of Place (CDOP)
- Computing Place

A central concern across these projects is how knowledge about places can be represented, assembled, organized, and made available computationally.

Gazetteers provide an instructive historical model. They range from simple lists of place names and locations to extensive descriptive resources containing information about geography, environment, history, and cultural significance.

WHG addresses important dimensions of historical place identity, including names, locations, types, temporal information, relationships, and sources. But a gazetteer page could potentially convey much more about the environmental setting of a place.

During WHG development, discussions with Ruth Mostern included the possibility of automatically generating environmental descriptions for place pages. Some initial environmental context was provided through biome or ecoregion identification, but the broader ambition remained unrealized.

EDOPS provides infrastructure that could support a substantially richer form of environmental place description.

### 2.2 Environmental signatures as structured place descriptions

The central product of EDOPS is an environmental signature: a structured aggregation of environmental variables assembled from multiple datasets and associated with geographic units based on hydrological basins.

These signatures make environmental characteristics available in a consistent, computationally accessible form.

A signature is not itself a research conclusion or an explanation of historical events. It is a structured environmental characterization derived from source data and geographic processing.

The signatures can support several kinds of operations:

- Retrieving environmental characteristics associated with a place or location.
- Comparing the environmental characteristics of different places or sets of places.
- Enriching existing geographic and historical records.
- Joining environmental information to other geographically referenced datasets.
- Exploring spatial distributions and associations involving environmental variables.
- Supporting downstream computational analyses in other research environments.

The hydrological basin framework, selected variables, aggregation methods, source datasets, and temporal coverage all impose representational choices and limitations. EDOPS does not provide a complete environmental history of any place, nor does it claim to.

These choices should be documented and inspectable.

The service is intended to provide useful environmental evidence, not to make that evidence exhaustive or interpret it automatically.

### 2.3 Infrastructure rather than a prescribed research program

EDOPS is fundamentally a **data service and research infrastructure**, rather than an application designed to answer one particular scientific question.

Its purpose is to expose environmental information in a form that can be retrieved, inspected, compared, and incorporated into other computational systems.

The environmental signature is the primary deliverable.

The dashboard, visualizations, examples, and API are ways of making that deliverable accessible and useful.

This distinction is critical. EDOPS should not be judged solely by the particular research questions its developer has chosen to explore.

A successful data service can support rigorous scientific investigations, exploratory analysis, descriptive applications, and forms of inquiry that its developer has not anticipated.

The examples supplied with EDOPS are therefore neither exhaustive nor prescriptive.

## 3. The Role of the *Using EDOPS* Page

The *Using EDOPS* page should communicate what researchers and other users might do with environmental signatures once those signatures become available.

It performs a different function from technical documentation, the signature dashboard itself, or the API reference.

Technical documentation explains how the service works and what its data represent.

The *Using EDOPS* page shows the signatures being put to work.

Its examples are drawn from actual development and experimentation, not hypothetical applications invented merely to promote the service. They demonstrate capabilities that have already been implemented and exercised.

However, the examples should not be presented as equivalent to finished research.

### 3.1 Examples of use versus exemplars of research

This distinction emerged as one of the most important conclusions of the discussion.

An **example of use** demonstrates how a resource or capability can be applied to some problem.

An **exemplar of research** demonstrates a completed investigation whose methods, evidence, and conclusions meet the standards of a relevant research discipline.

The *Using EDOPS* examples belong primarily to the first category.

Some necessarily cross into the territory of substantive research questions. The Societies exploration, for example, asks about possible relationships between environmental characteristics and cultural traits.

But presenting a question, assembling relevant data, and exploring its possible answers are not equivalent to conducting a completed scientific investigation.

The examples should communicate what can be explored, what the interface makes visible, and what EDOPS contributes to the process.

They need not produce statistically supported conclusions.

### 3.2 What constitutes a successful demonstration?

A useful criterion for evaluating each example is:

**Does this example make a capability of environmental signatures apparent that was not obvious before?**

This criterion is more appropriate than asking whether the example establishes an important research finding.

A successful example might demonstrate that environmental signatures can be used to characterize historical places, compare geographic regions, or examine the environmental distributions of culturally defined populations.

The example succeeds if it makes a meaningful analytical possibility visible, even if further investigation would be needed before making substantive claims.

### 3.3 The intended audience

The audience for the v1 release includes potential users with a range of disciplinary backgrounds.

Environmental scientists may find particular examples methodologically elementary. Historians or anthropologists may recognize substantial unresolved questions. Technical users may be more interested in the API and data structures than in the examples themselves.

These reactions are not necessarily failures of the page.

The goal is not to convince every visitor that the existing demonstrations constitute sophisticated disciplinary scholarship.

It is to help visitors recognize the service's capabilities and consider how environmental signatures might be useful in their own work.

In particular, a February, 2027 Pittsburgh meeting may introduce EDOPS to researchers capable of pursuing applications or extensions that lie beyond the developer's current expertise, interests, or resources.

EDOPS v1 should be presented as functioning infrastructure with demonstrated possibilities for further use.

## 4. The Societies Exploration: What It Is and What It Is Not

The Societies panel is the most instructive example of the communication difficulty because it comes closest to resembling a conventional research study.

It was developed as an exploratory investigation using cultural data from D-PLACE and environmental signatures from EDOPS.

The initial question concerned possible associations between environmental characteristics and the geographic distribution of encoded cultural traits.

Two Ethnographic Atlas variables were selected, including EA034, concerning high gods, and EA042, concerning dominant subsistence.

The application allows users to select particular encoded values of these traits and examine the societies associated with them.

### 4.1 The high-gods exploration

One example discussed in detail was the EA034 value *Active, supporting morality*.

Selecting this value produces a mapped distribution of societies for which that response was recorded.

The interface then displays the environmental characteristics of the basins associated with those societies.

The environmental scan displays distributions across five selected dimensions:

- Aridity
- Temperature
- Seasonality
- Ruggedness
- Landform position

These displays situate the environmental values associated with the selected societies in relation to the broader range of values represented in the joined dataset.

The user can inspect whether the selected societies appear to occupy relatively concentrated, dispersed, or distinctive portions of these environmental distributions.

This is an exploratory comparison. It does not establish that any environmental variable explains the occurrence of the selected cultural trait.

### 4.2 The introduction of language families and Galton's problem

During development, Claude raised the relevance of **Galton's problem**, a longstanding methodological concern in comparative anthropology.

Societies sharing a cultural trait cannot necessarily be treated as independent observations.

Similarities may reflect:

- Shared cultural ancestry.
- Linguistic relationships.
- Historical transmission or diffusion.
- Geographic proximity and interaction.
- Independent responses to similar environmental conditions.

A geographic association between a cultural trait and an environmental characteristic therefore does not, by itself, establish an environmental explanation.

The application was extended to include a language-family distribution visualization.

The language-family donut chart allows users to inspect the composition of the selected society population. Interacting with a language-family category changes the mapped selection and environmental distributions accordingly.

This makes it possible to examine differences between the full set of societies sharing an encoded trait value and particular linguistic subsets.

The addition was motivated by the need to consider potential cultural and historical relationships alongside environmental associations.

It was not intended as a complete solution to Galton's problem.

Language-family affiliation is an imperfect proxy for shared cultural history. Language, geographic proximity, diffusion, and common descent can be difficult to disentangle. Visual selection of linguistic subsets cannot substitute for statistical controls or phylogenetic and spatial modeling.

Nevertheless, the interaction introduces a useful comparative dimension and exposes some of the complexities involved in interpreting cultural-environmental patterns.

### 4.3 Encountering prior research: Botero et al. (2014)

After the Societies exploration had been developed, a relevant published study was identified:

**Botero, Carlos A., et al. (2014). “The ecology of religious beliefs.” Proceedings of the National Academy of Sciences.**

The paper investigates relationships between environmental conditions and belief in moralizing high gods, using the same underlying Ethnographic Atlas variable (EA034) represented in the EDOPS exploration.

The study predates the publication of D-PLACE, which subsequently provided access to the underlying ethnographic data alongside other cultural datasets.

Botero and colleagues carried out a substantially more rigorous and comprehensive investigation, using additional data and formal methods to address ecological associations and the non-independence of societies.

The paper explicitly discusses Galton's problem.

Its discovery changed the developer's understanding of the status of the EDOPS exploration.

The Societies panel should not be presented as an original investigation that establishes conclusions comparable to those of Botero et al.

Nor should it be retroactively reframed as a replication, improvement, or methodological challenge to their work.

It remains a much more modest exploratory use of environmental signatures.

The Botero paper can be cited in supplementary explanatory material as an example of the kind of disciplinary investigation required to pursue the high-gods question rigorously.

A thorough comparison of the two approaches is not necessary for the *Using EDOPS* page.

### 4.4 The appropriate characterization

The Societies panel should be described as an **interactive exploration of environmental distributions associated with selected ethnographic traits**, with the ability to examine geographic patterns and linguistic subsets.

Its primary value as an EDOPS example lies in demonstrating that environmental signatures can be joined to geographically referenced cultural observations and made available for comparative visual exploration.

The panel allows visitors to ask questions, inspect patterns, and identify possible directions for further investigation.

It does not provide evidence sufficient to establish causal or statistically supported relationships between environmental conditions and cultural attributes.

It is not necessary to diminish the example by apologizing for its preliminary status. Equally, its presentation should not imply a level of analytical rigor or explanatory power it does not possess.

An appropriate description should distinguish between:

1. What data have been brought together.
2. What the interface allows the visitor to inspect.
3. What kinds of questions those comparisons might suggest.
4. What the resulting displays cannot establish.

The final point need not dominate the interface, but it should be explicit wherever interpretation could otherwise exceed the evidence.

### 4.5 Recommended explanatory structure

The existing Societies panel can be accompanied by a small amount of contextual prose, potentially at different levels of detail.

**Navigation description:** A brief invitation identifying the cultural-environmental comparison. It should remain question-oriented rather than assertive.

**Panel introduction:** A short explanation of the selected ethnographic traits, their association with EDOPS environmental signatures, and the interactive comparative views.

**Optional explanatory modal:** A fuller account of the exploratory motivation, the environmental scans, language-family interaction, methodological limitations, and relevant published research.

The modal could explain Galton's problem and reference Botero et al. without making the entire development history of the exploration central to the presentation.

The *Using EDOPS* page does not need to become a history of how the Societies exploration was conceived and implemented.

Its purpose is to show a useful capability of the service.

## 5. Positioning the Other Examples

The discussion concentrated on Societies, but the underlying distinction applies to the other demonstrations as well.

### 5.1 World Historical Gazetteer / place enrichment

*Expanded 7 Dec 2026 as raw material for the illustrated narrative. Figure suggestions are marked [Figure: …].*

#### What the example is

The World Historical Gazetteer's place pages now carry an environmental profile from EDOPS: a few short sections describing the place's setting, written by rule from data, with charts and links. It is the most direct demonstration of EDOPS as infrastructure for place description, and the only example in which EDOPS is used by another project, live.

It makes no claim about history or culture. It describes a place's environment, so that a gazetteer can say more about a place than where it is and what it is called.

[Figure: a WHG place page with its Environment section open (London, Missouri)]

#### Why a gazetteer wants this

- WHG's place pages long carried a single environmental line: the place's ecoregion or biome. Karl and Ruth Mostern both saw this as a shortcoming. They wanted prose on a place's site and situation, and that wish was one of the reasons EDOPS appealed to Ruth from the start.
- A gazetteer is about places, and much of what makes a place what it is lies in its setting: how high it sits, what climate it has, what water reaches it, what land surrounds it. A short, accurate description of that setting is useful to anyone reading about the place, whatever their question.
- EDOPS also gives WHG's users a way in to the full environmental data, through a link to the place's signature.

#### What a profile says

A profile has up to eight short sections: Setting, Climate, Water, Land and geology, Land cover around 2000, Surroundings, Coast and reach, and About these figures.

- **Setting** describes the place itself: its elevation, the ecoregion at the point, the elevation range of its basin.
- **The other sections** describe the river basin that contains the place (Level 6 of HydroBASINS, about 8,000 km² on average), or the basins around it, and say so. Climate gives rainfall and temperature with their seasonality and the UNEP aridity class; Water says where water comes from and goes to, and names a nearby river where there is one; Surroundings compares the basin with its neighbours.
- **About these figures** says which statements are about the point and which about the basin, and credits the sources.
- Each section is labelled with its scope (point, basin, neighbours), so a reader is never left to guess what a figure describes.
- A statement appears only where the data support it. Silence is deliberate: a basin with no permafrost says nothing about permafrost.

[Figure: one complete profile (Tbilisi), sections labelled]

#### How a profile is written

- Fixed rules choose which statements are true of a place; a template supplies the wording of each statement; the values come from the data. No one writes a profile by hand, and no language model is involved. Every profile is labelled as generated by rules.
- The wording lives in one file of templates, separate from the rules and the data, so it can be revised (for instance after review by WHG's editors) without recomputing anything.
- The sample page shows each profile beside its template view: the lines the rules chose, with their slots unfilled, so a reader can see exactly which parts come from data.

[Figure: the sample page, a profile beside its template view (Timbuktu or Santa Fe)]

- Sources are those of the signature, chiefly BasinATLAS (HydroSHEDS), with RESOLVE ecoregions, HydroRIVERS and Natural Earth for rivers and coast, OpenStreetMap and Wikidata for river names, and an elevation service for the point. Each response lists the sources it drew on, with their citations and licences, and carries a citation string for EDOPS itself.

#### How WHG uses it

- WHG calls two EDOPS endpoints for a place: `/api/signature` for the values (which it charts) and `/api/profile` for the text. It assembles its Environment section itself. No endpoint was built specially for WHG; both are general, open to any caller. That design followed Stephen Gadd's own proposal, and WHG's existing code, which already parsed the signature in detail.
- WHG shows the sections, links, citation and sources as EDOPS sends them, with the licence statement.
- WHG works at Level 8 (finer basins, about 700 km²). Profiles are written at Level 6, so a Level 8 request gets the profile of the Level 6 basin that contains it, and says so. WHG's page explains that the text describes the larger basin while its values and charts describe the Level 8 basin inside it. Level 8 profiles are planned once their text has been read and judged at that size.
- Where a WHG record has dates, its charts include time series: the regional drought atlases (GEDA for Eurasia, LBDA for the contiguous US) and the Last Millennium Reanalysis, each charted separately, never pooled.

[Figure: a dated WHG record with drought charts (Bangor, with GEDA)]

- WHG's new "loci" (clusters of attestations of the same place from several gazetteers) raise a question EDOPS doesn't answer for WHG: which point or area represents the place. EDOPS describes the environment of the geometry it receives; which place that geometry stands for is the gazetteer's question. A locus can be served by a profile per member point, members in the same basin sharing a basin description.

[Figure: a WHG locus page (Porto)]

#### What it demonstrates, and its limits

- That environmental signatures can be turned into readable, accurate, attributable descriptions of places, at scale and on request (a profile takes well under a second).
- That a separate project can take them up quickly: WHG's developers had the profile working on their pages within a day of its release.
- Limits: a profile describes a point and its basin as the datasets record them, mostly in the present day; it doesn't describe the place at a past date, and it doesn't judge whether the gazetteer's point is the right one. Odd values in the sources are reported as they are, not corrected.

#### Links for the narrative

- WHG's development site, open to all: London, Missouri, and Bangor (dated, with GEDA); a Porto locus.
- The ten sample profiles, with the template view, on Using EDOPS.
- The API guide's profile section.

### 5.2 African Regions / regionalization

*Expanded 7 Dec 2026 from Karl's account and his Braga talk (`braga_8min_expanded.pdf`), as raw material for the illustrated narrative. Not all of it belongs in the narrative; some is background that should inform its tone.*

#### What the example is

The African Regions example sets the environment beside a regionalization made by historians. It maps the 34 pre-colonial subregions of Lovejoy et al. (2021), links each to the passage in their article where its extent is reasoned out, and lets the visitor paint environmental variables from EDOPS across the regions, basin by basin.

It does not test whether the regions are right, nor propose different ones. It asks what environment each region actually contains, and puts that beside the reasons its authors gave for drawing it.

It is a demonstration of a different use of signatures from Societies: characterizing and comparing areas, rather than points.

#### The regionalization and its authors

- Henry B. Lovejoy, Paul E. Lovejoy and seven co-authors, "Defining Regions of Pre-Colonial Africa: A Controlled Vocabulary for Linking Open-Source Data in Digital History Projects," *History in Africa* 48 (2021), 9–34, doi:10.1017/hia.2020.17. Open access, CC BY 4.0. It revises their 2019 version after a panel at the African Studies Association that year.
- Six broad regions and 34 subregions, for pre-colonial Africa before about 1900.
- Its purpose is practical. In the authors' words, a region is "an area or division with definable characteristics but not always fixed boundaries", and the regions "serve as data containers or 'buckets' into which data can be allocated for the classification, aggregation, linking, and dissemination of open source information."
- It replaces Philip Curtin's eight Atlantic-facing coastal regions (1969), entrenched by the Voyages database, with regions free of slave-trader terminology, colonial borders and modern states, and able to handle overland, Saharan and Indian Ocean movements as well as Atlantic ones.
- The authors stress that the regions are approximate, with "fluid or fuzzy borders", following Patrick Manning's approach to population estimates.
- The types of evidence behind the region definitions (as Karl summarized them for Braga): historical economic activity (slave-trade infrastructure, states); physical geography (rivers, lakes, mountains, coastlines); and peoples (ethnonyms and language). Environment runs through the second and is acknowledged in the article's account of polities and peoples "within changing continental ecosystems, elevations, or along sources of water"; many subregion names are environmental (Rainforest, the Savannas, Rivers, Forests, the Saharan divisions).

#### How Karl came to it (background)

- Karl met Paul and then Henry Lovejoy through a group of Africanists at Vanderbilt, who invited him to meetings because of World Historical Gazetteer. Henry's work, and that of others, depended on a regionalization of Africa, and they weren't satisfied with the existing ones.
- Karl offered to publish the regions as a WHG dataset, an additional venue for the work. It is published there: "Pre-Colonial African Subregions", Lovejoy, H. (2022), doi:10.60681/whg-dataset-1155.
- In 2026 Ruth Mostern convened a two-part workshop on representing regions at Spatial Humanities 2026 (University of Minho, Braga, 23 September). With no paper or poster of his own there, Karl built the African Regions panel to show EDOPS in that setting. His aim: to expose the implications of environment in processes of regionalization, and to make the case that environment is intrinsic to them.

#### The Braga talk (8 minutes), as a storyline

The talk, "Environmental Dimensions of {Regions}", ran:

1. Karl's work, and Computing Place and EDOPS (then v0.4: Sandbox, Workbench, Data Explorer).
2. Regions in GIScience: regions and vague or indeterminate boundaries (Montello; Galton on the ontological status of boundaries; Cohn and Gotts's "egg-yolk" regions; Burrough and Frank, *Geographic Objects with Indeterminate Boundaries*; Paasi on region and regional identity).
3. Karl's own regions work: Topotime (an Axial Age), LPDraw (Transoxiana), Polish territory, CPDraw (Galicia, in progress), and Linked Places format geometries with time and relations.
4. The Lovejoy subregions as a WHG dataset; the article's definition of a region, the "buckets" purpose, and the three types of evidence.
5. The African Regions panel: aridity painted across the regions (Level 8 basins, with rivers); maximum elevation, with the Western Savanna region outlined; aridity with the D-PLACE societies overlaid.
6. A single society, the Banda in the Rainforest region: subsistence "extensive agriculture", high gods "otiose" ("a high god is believed to exist, but is not concerned with human affairs"); then all the societies coded "otiose", which sit south of the Sahel, in the wetter zone.

That last step is where African Regions meets Societies: the Sahel thread (Karl's note below).

#### What the panel does

- The 34 subregions on a map, each selectable. A selected region shows its name, its broad region and, under "From the article", the passage that gives its rationale (verbatim, with pages).
- "Paint a variable": one environmental measure across all the regions, coloured by basin at Level 6 or Level 8. The colours are basin values, not a regional summary, so the variation within a region shows. Level 6 to Level 8 changes the grain.
- Layers: regions, rivers, and the D-PLACE societies; a selected society shows its subsistence and high-gods codes, each with a link to the trait's distribution.
- A link to the selected region's signature.

#### What it shows

- Some region boundaries follow strong environmental gradients; the Sahara's southern edge, the aridity border along the Sahel, is the starkest. Some don't, and a region named for one environment can contain several.
- Painted by basin, a region's internal variety is visible, which a single regional value would hide.
- Laid over the regions, the D-PLACE societies let cultural codings be read against both the regions and the environment.

To be written from the implementation: which regions come out environmentally coherent on which measures, and which mixed. (The development records, including the exogenous-water flag and its threshold among the 34 regions, are in the project files.)

#### Reception at Braga

The general sense was that, yes, environment is part of regionalization. Karl's point that it is intrinsic did not noticeably change the wider discussion, and apart from WHG, already a user of the API, he recalls no particular expressions of interest. Not for the narrative, but it bears on its tone: the narrative should show, not argue.

#### Framing for the narrative

- Show the regionalization's reasoning and the environment side by side; don't critique the regions or the authors. Their regions were designed as flexible data containers, not natural units, and they say so.
- What EDOPS adds is the environmental description of each region as drawn: what it contains, how uniform or varied it is, and where its edges coincide with environmental change.
- Limits: the environmental data are mostly modern (the aridity and elevation shown are present-day values), while the regions describe Africa before about 1900; boundaries that coincide with environmental gradients are a prompt for explanation, not one.
- Demonstrator: African Regions. The narrative links to it, and to Societies for the Sahel thread.

KG: a thread of interest to me involving both Societies and African Regions is the abrupt border where "Active, supporting morality" for the EA034 "High Gods" does not extend south of the Sahel. The link to the spread of Islam, and the 2nd order environmental factor of increased moisture (jungle) and tsetse flies having kept both the trade preceding Islamism and the spread of that religion from spreading further south. The Societies tool shows the dividing line in societies, and the Regions tool shows the stark aridity border.

### 5.3 Pueblo / historical-environmental inquiry

*Expanded 7 Dec 2026 from Karl's account, `rubrics/Pueblo_notes.md` and a first pass through the literature, as raw material for the illustrated narrative. Figure suggestions are marked [Figure: …]. The literature summary is a starting point to check, not a review.*

#### What the example is

A known-answer test. The movement of Ancestral Pueblo people out of the Four Corners in the late 1200s, and their settling of the northern Rio Grande, is one of the most studied episodes in North American archaeology, and climate is part of the accepted account. The example asks whether EDOPS's data, read for the origin and destination over the centuries before and after, agree with what is already known.

It differs from the other examples in purpose: it is less a demonstration of a new use than a check on the instrument. An unstudied case gives no basis for judging whether EDOPS's output is right; a well-studied one does.

[Figure: map of the Four Corners and the northern Rio Grande, origin and destination basins outlined]

#### Why Karl chose it (background)

Karl knows the region: time spent in Santa Fe, travel through the Four Corners, through Pueblo country, and across the Hopi mesas, where people stayed put and did not migrate, and where katsinas are called on for rain. He has a fondness for the place and an interest in the phenomenon, and it is well studied, so the only thing EDOPS can honestly do is see what its data say about the period leading up to and following the migration.

#### What the research establishes (a working summary)

- **The scale and timing.** Pueblo people lived in the northern San Juan (Mesa Verde) region for more than seven hundred years; by the end of the 1200s tens of thousands had left (Glowacki 2015). The final depopulation came between about 1250 and 1280 (Schwindt et al. 2016, citing Glowacki 2015, Kohler et al. 2010, Ortman 2012).
- **The Great Drought.** Drought was evident by the mid-1200s and most severe from 1276 to 1299, A. E. Douglass's "great drought" (Douglass 1929, 1946). Reconstructions of where rain-fed maize could be grown suggest the drought was not catastrophic everywhere but made farming extremely difficult (Bocinsky and Kohler 2014; Schwindt et al. 2016). Some 40,000 people left the Mesa Verde area as drought shrank the niche in which they grew maize (Bocinsky and Kohler 2014).
- **Not the worst drought.** In duration and reduced precipitation, the Great Drought was less severe than earlier ones, in the early 800s and in 1130–1180, whose effects are less clear; the 1130–1180 drought coincides with the decline and reorganization of the Chaco system (Crow Canyon). Three intense droughts, early 1000s, mid-1100s and late 1200s, are linked to stress in Ancestral Pueblo and other cultures (Benson et al. 2007).
- **Not climate alone.** There is broad agreement that the Great Drought contributed, together with social, political and economic factors (Crow Canyon). Glowacki (2015) puts social history at the centre: religious change, sociopolitical organization, eastern and western identities, an Aztec–Chaco ideology, and late intensification, "just as important as deteriorating climate". Violence and population pressure are part of the picture (Kohler et al. 2014; Glowacki 2015).
- **Where people went.** Ortman (2012) makes the strongest case for a large-scale migration from the Four Corners to the northern Rio Grande in the late 1200s, with the Tewa language coming from the Four Corners; turkey DNA (Ortman and colleagues, 2017) adds a further line of evidence. Not everyone agrees on the scale: some see a few families joining Tewa people already living on the Rio Grande.
- **The Hopi mesas and the katsinas.** The katsina cult spread from about 1300 (dating to check in Adams); Adams (1991) argues it helped the new, aggregated villages hold together and integrate people of different origins. Those who stayed on the Hopi mesas did so in a dry place, by other means.

#### Chaco or Mesa Verde?

The example's working title, "Chaco to the Rio Grande", runs together two chapters. Chaco's regional system declined in the mid-1100s, with the 1130–1180 drought; the late-1200s migration to the Rio Grande was mainly from the Mesa Verde region. The narrative may be clearer with Mesa Verde as the origin and Chaco as an earlier episode in the same story, or with both as origins compared. To decide.

#### What EDOPS can show

From `rubrics/Pueblo_notes.md`:

- **What confirms that the data are served correctly:** the drought record. The regional drought atlas for North America (LBDA) is built largely from the same Southwest tree-ring chronologies the drought literature rests on, so EDOPS showing late-1200s drought in the Four Corners is close to guaranteed. It confirms the plumbing, not the model.
- **What tests the model, independently:** the water. The Rio Grande carries snowmelt from the Colorado mountains; Four Corners basins depend on local rain. EDOPS's upstream against local precipitation, its exogenous water flag, discharge and basin aggregation come from HydroATLAS and EDOPS's own methods, not tree rings. If the destination's signatures show water arriving from elsewhere, buffering it against local drought, that is an independent line of evidence consistent with the accepted account.
- The narrative says which is which.

[Figure: Band T for an origin basin and a destination basin, 1100–1400, LBDA drought, the Great Drought marked]

[Figure: the Water section or signature of a Rio Grande basin beside a Mesa Verde basin: upstream against local precipitation, exogenous water]

[Figure: HYDE land use for the same span, if it says anything at that scale]

#### What the example hopes to demonstrate

Whether EDOPS's data support a known historical and cultural process: that the environmental evidence it holds, read for the places and centuries involved, is consistent with the drought-and-water account that research has built from many other lines of evidence. If it is, that is some assurance that the instrument reads the past correctly where it can be checked, and grounds for trusting it a little further where it can't. If it isn't, that is worth knowing, and saying.

It does not try to explain the migration, or to weigh climate against social causes. That is the historians' and archaeologists' work, which the narrative cites.

#### Possible further beat: the Hopi mesas

Why could people stay on the Hopi mesas through the same drought? EDOPS can't answer that, but it can describe the mesas' basins beside the Mesa Verde and Rio Grande basins: whether their water is local or arrives from elsewhere, how arid they are. A short comparison could sit at the end of the narrative as a question, not a finding.

[Figure: a Hopi mesa basin's profile beside the origin and destination]

#### Before it can be built

- Choose the origin and destination basins (Mesa Verde, Chaco, which Rio Grande reaches).
- Look at the water-routing measures for those basins early: if they don't show the contrast, the example loses its independent part.
- LMR's 2° cells may not separate origin from destination; check the cells under each.
- LBDA is now served on every scope, so the drought record is available.

#### References to check and cite

- Adams, E. Charles. 1991. *The Origin and Development of the Pueblo Katsina Cult.* University of Arizona Press.
- Benson, L. V., M. Berry, E. Jolie, J. Spangler, D. Stahle, and E. Hattori. 2007. "Possible impacts of early-11th-, middle-12th-, and late-13th-century droughts on western Native Americans and the Mississippian Cahokians." *Quaternary Science Reviews.*
- Bocinsky, R. Kyle, and Timothy A. Kohler. 2014. "A 2,000-year reconstruction of the rain-fed maize agricultural niche in the US Southwest." *Nature Communications* 5:5618. doi:10.1038/ncomms6618.
- Bocinsky, R. Kyle, Johnathan Rush, Keith W. Kintigh, and Timothy A. Kohler. 2016. "Exploration and exploitation in the macrohistory of the pre-Hispanic Pueblo Southwest." *Science Advances* 2(4):e1501532.
- Crow Canyon Archaeological Center. 2024. "The A.D. 1130–1180 Megadrought in the Northern Southwest" (S. C. Ryan).
- Douglass, A. E. 1929, 1946 (the "great drought").
- Glowacki, Donna M. 2015. *Living and Leaving: A Social History of Regional Depopulation in Thirteenth-Century Mesa Verde.* University of Arizona Press.
- Kohler, Timothy A., Mark D. Varien, and Aaron M. Wright (eds.). 2010. *Leaving Mesa Verde: Peril and Change in the Thirteenth-Century Southwest.* University of Arizona Press. (Title from memory; check.)
- Kohler, Timothy A., et al. 2014, on violence in the Mesa Verde region (cited in Bocinsky and Varien 2017; details to check).
- Ortman, Scott G. 2012. *Winds from the North: Tewa Origins and Historical Anthropology.* University of Utah Press.
- Schwindt, Dylan M., R. Kyle Bocinsky, Scott G. Ortman, Donna M. Glowacki, Mark D. Varien, and Timothy A. Kohler. 2016. "The Social Consequences of Climate Change in the Central Mesa Verde Region." *American Antiquity* 81(1):74–96.
- Varien, Mark D., Scott G. Ortman, Timothy A. Kohler, et al. 2007. "Historical Ecology in the Mesa Verde Region: Results from the Village Ecodynamics Project." *American Antiquity.* (Details to check.)
- For LBDA: Cook et al. 2010 and the v3 documentation, as in EDOPS's source registry.

### 5.4 Northern Song / a polity changing over time

*Added 7 Dec 2026 from Karl's account, as raw material for the illustrated narrative. Figure suggestions are marked [Figure: …].*

#### What the example is

The Northern Song state's territory, at three dates a few years apart, with EDOPS's aridity index painted on the basins inside it. In under two decades the state expanded south into markedly wetter country, and the three maps show it at a glance.

It demonstrates something none of the other examples do: a polity's environment read through time, as its boundaries change. Cliopatria supplies the polity's territory at each date; EDOPS supplies the environment of the basins that territory encloses. The same can be done for any polity Cliopatria covers; Northern Song is the case that was tried first.

[Figure: the triptych, Northern Song at 962, 970 and 980 CE, aridity by basin, same extent and zoom in all three]

#### How it came about (background)

- Very early in the work that connected Cliopatria's polity boundaries to EDOPS, Karl asked, while working through a notebook with Claude Code, to see the Northern Song polity, a case Ruth Mostern knows well as a historian of the period and region. He wanted to map a transition: the territory expanding southward over a short span, into land much wetter than at the start.
- Claude Code produced three maps. They were made into a triptych and, kept at one extent and zoom so that they register exactly, used as a slide transition: the territory grows across a fixed frame.
- It was very effective. Shown to Ruth, it was the "hero shot" that convinced her of EDOPS's potential value, because it put an environmental dimension on a process she knows in detail.

#### What the maps show

- Three dates: 962, 970 and 980 CE. The number of basins inside the territory rises from about 1,400 to about 2,600 to about 4,200.
- The early territory, in the north, is mostly dry; the expansion takes in the humid south. By 980 the state's environment is a different thing from what it was in 962.
- The basins are coloured individually, so the variety inside the territory is visible, not averaged away.

[Figure: the same three dates in the Dashboard, Polities, Northern Song selected, with the aridity map]

Historical context for the narrative (Karl to confirm or correct): the Song was founded in 960 and in the following two decades absorbed the southern kingdoms (Jingnan and Hunan in 963, Later Shu 965, Southern Han 971, Southern Tang 975, Wuyue 978) and Northern Han in the north (979).

#### And what was the climate doing then?

A planned beat, not yet made. EDOPS now also holds the Last Millennium Reanalysis (LMR), which reaches the 960s and 970s. In the Dashboard it is the polity's Band T for, say, 960–980.

[Figure: Northern Song, Band T for 960–980, LMR temperature, precipitation and drought (PDSI)]

What it can and can't say:

- The aridity maps and LMR measure different things. The aridity index is absolute and modern: how wet each basin is, from present-day climate; its point is the contrast between places, a dry north and a humid south. LMR gives departures from its own long-term mean (850–1850 CE): whether those years were wetter, drier, warmer or cooler than usual in each grid cell. It says nothing about whether the south was wetter than the north.
- So LMR can't contradict the triptych. It answers a different question: was the climate unusual while the expansion happened? If the north was in drought in those years, that adds to the story, with caution. If nothing stands out, that is a result too: the expansion moved into wetter country in ordinary times.
- Resolution: LMR's cells are about 2° (some 200 km), coarse, but the Song territory spans many of them, enough for "north against south" and "these years against normal".
- GEDA, the Eurasian drought atlas, begins in 1000 CE, so it doesn't reach this span.

#### How to recreate it now

- Northern Song is one of the polity examples in the Dashboard (and on the splash page's polity list). Choosing it at a date gives the polity's basins and signature; the map can be painted with the aridity index.
- Karl has static screenshots and can make more; for the narrative, three screenshots at the same extent and zoom will reproduce the triptych in the v1 interface.
- The original triptych, as a figure, is in the September summary (`EDOP_summary_20260909.pdf`, Figure 1). Its caption says "an 18-year period in the 11th century", but the maps are dated 962, 970 and 980 CE: 18 years in the 10th century. Correct the caption wherever the figure is reused.

[Figure: one date's signature in the Dashboard, the polity's environment as numbers, beside the map]

#### What it suggests, and its limits

- What it makes visible: that a polity's environmental footing can change quickly as it expands, and that this can be seen, and measured, from the polity's boundaries and a set of environmental variables. That is a question a historian might take further: what did ruling a wetter south mean for revenue, agriculture, transport, administration?
- Limits:
  - The aridity values are modern (the 2008 dataset in the original figure; BasinATLAS's own in the Dashboard). The maps show where the state reached, measured by today's climate, not the climate of the 960s. EDOPS's historical climate data can add what is known of conditions at the time, more coarsely: the Last Millennium Reanalysis covers the 960s; the regional drought atlas for Eurasia (GEDA) begins in 1000 CE, just after this span.
  - The boundaries are Cliopatria's: approximations of a state's extent at a date, as any historical boundary is.
  - Seeing the expansion move into wetter land doesn't explain the expansion, nor say that the environment mattered to it. It sets the environment beside the history.

#### Links for the narrative

- The Dashboard with Northern Song loaded at each date (permalinks).
- Cliopatria, for the polity boundaries.

### 5.5 A range of possible applications

Considered together, the examples span different relationships between environmental information and research activity:

| Example | Primary capability illustrated |
|---|---|
| WHG / place enrichment | Adding environmental descriptions to place records |
| African Regions | Comparing and characterizing environmental regions |
| Societies | Exploring environmental distributions associated with cultural traits |
| Pueblo | Bringing environmental information into historical inquiry |
| Northern Song | Mapping a polity's environment as its territory changes over time |

KG: possibly Northern Song expansion into wetter regions over a short period. This was a "hero shot" that sold Ruth - as a historian of the period and region - on EDOPS potential value

These are different applications of the same underlying environmental signature service.

The range is important. It demonstrates that EDOPS is not tied to one kind of inquiry.

The examples should also be understood as a small selection of possible uses, limited by what has been developed so far.

Other users may identify applications that differ substantially from these demonstrations.

## 6. The Introductory Splash Panel

The *Using EDOPS* page currently opens with an introductory panel that does not display one of the individual examples.

This is an important opportunity.

Rather than using the opening panel merely as a navigation aid, it can establish the conceptual framework within which all subsequent examples should be understood.

The introductory panel can solve much of the communication problem centrally, reducing the need to explain the epistemic status of each exploratory example repeatedly.

### 6.1 What the introduction needs to communicate

The introductory panel should establish four ideas.

**First: EDOPS is a data service.**

It assembles environmental information from multiple sources and makes environmental signatures available for places through a common geographic framework.

**Second: the examples demonstrate possible uses of those signatures.**

They show ways the data can be incorporated into place descriptions, regional comparisons, and exploratory historical or cultural inquiry.

**Third: the examples are not completed research studies.**

They are preliminary explorations and working demonstrations intended to reveal possibilities rather than establish scientific findings.

**Fourth: the underlying signatures are available for other uses.**

The dashboard and API make it possible for researchers and developers to pursue their own questions and applications beyond those illustrated here.

This fourth point is particularly important because it prevents visitors from mistaking the existing examples for the intended limits of the system.

### 6.2 Recommended tone

The introductory statement should be:

- Clear and straightforward, avoiding promotional language.
- Confident about what EDOPS actually provides.
- Modest about what the exploratory examples establish.
- Inviting toward further inquiry and independent applications.

It should not read like an apology for methodological incompleteness.

Nor should it describe the examples as completed research contributions.

The point is to establish their intended function accurately.

### 6.3 Candidate introductory text

The following is a working formulation, not a final editorial decision:

> EDOPS brings together environmental variables from global datasets and makes them available as place-based signatures, organized by hydrological basins.
>
> The examples here illustrate ways these signatures can be used to explore questions about places, regions, and human history. They are preliminary investigations, intended to suggest possibilities rather than establish research findings.
>
> The underlying data are also available through the API for computational analysis and integration with other research tools.
>
> Choose an example on the left.

This text reflects the main conclusion of the discussion.

The particularly important wording is:

**“Intended to suggest possibilities rather than establish research findings.”**

It conveys the status of the examples without devaluing them.

An alternative could emphasize that these are applications developed so far, rather than a prescribed set of uses. This may help encourage visiting researchers to imagine their own applications.

### 6.4 Visual design considerations

The current splash panel has ample open space. There is no particular need to fill it with lengthy explanatory prose.

A small number of carefully composed paragraphs may suffice.

The individual navigation entries can remain concise and question-oriented.

Longer methodological explanations can be available within specific example panels or through optional modals and links.

The introductory panel establishes the general framing; the example panels explain the particular applications.

## 7. Communication Strategy for the v1 Release

The v1 communication problem should be understood in terms of the project’s actual scope.

EDOPS is a substantial environmental data infrastructure produced through a limited development effort.

Its creator has deep experience in geographic information, geosemantics, conceptual and data modeling, historical gazetteers, and research software, but does not claim specialized expertise across the environmental sciences or the many disciplinary fields in which EDOPS might be applied.

The examples reflect interests, questions, and experiments that arose during development.

Some touch on research areas in which there is already a sophisticated body of literature and methodology.

It is neither feasible nor necessary to carry every exploratory application to the level of a publishable research study.

The value proposition of EDOPS lies primarily in the environmental signature service itself: the capacity to deliver environmental characterizations in forms that can support additional inquiry.

This is the point the v1 release should communicate.

### 7.1 What the examples should invite visitors to do

Ideally, an interested visitor will recognize that EDOPS could be applied to a different set of geographic observations, historical places, cultural attributes, or environmental research questions.

The response we hope to encourage is not necessarily:

> This demonstration has established an interesting scientific result.

It is closer to:

> I have a geographically referenced dataset or research question. What might these environmental signatures allow me to examine?

That shift in audience expectations is central to the page.

### 7.2 Making limitations visible without allowing them to dominate

The source datasets, spatial aggregation framework, temporal applicability, and other methodological assumptions must be made available and explained.

For the exploratory examples, relevant interpretive limitations should also be stated.

However, the page need not become a collection of methodological disclaimers.

The distinction between data availability, exploratory analysis, and scientific inference can be established in the opening panel and reinforced selectively where needed.

The examples can then concentrate on demonstrating functionality and possible analytical value.

### 7.3 EDOPS as a starting point for other researchers

The February 2027 Pittsburgh meeting offers an opportunity to expose the service to researchers who may recognize new applications or important extensions.

This is part of the current rationale for releasing v1.

EDOPS cannot simultaneously pursue every avenue suggested by its environmental variables, geographic framework, and potential relationships to cultural and historical datasets.

The hope is that the functioning infrastructure will stimulate interest from people with relevant disciplinary expertise, research questions, and resources.

The *Using EDOPS* page should support that goal by showing a range of concrete applications without presenting them as the full scope of the service.

## 8. A Possible Visual Explanation of EDOPS

Near the end of the discussion, the idea emerged of producing a short animated visual explanation of EDOPS.

This is a related but distinct communication opportunity.

The initial concept involved representing an environmental signature as a JSON object and then showing how structured environmental values can become a readable description of a place.

The transformation could be depicted visually, with selected values highlighted and connected to the phrases produced from them.

This would make clear that the descriptive output is derived from underlying data according to explicit rules.

The process is inspectable, rather than a mysterious or opaque interpretive operation.

A possible sequence would move from:

**Place → Geographic association → Environmental data → Signature → Human-readable description**

A longer three-minute video could then illustrate how the same signatures can support comparison and exploratory research.

Two related visual presentations might eventually be useful:

1. **What EDOPS is and does:** An explanation centered on environmental signatures and their role in place description.
2. **What EDOPS signatures make possible:** An introduction to downstream applications, including examples from the *Using EDOPS* page.

A silent, text-led animated presentation may be preferable to one relying on spoken narration. Short intertitles and integrated explanatory labels could be combined with animated maps, data structures, and interface views.

Programmatic animation would be particularly suitable because actual EDOPS data, interface elements, maps, and values could be used rather than relying on generated imagery that might misrepresent technical details.

This is not a requirement for the immediate prose work, but it may provide a valuable complement to the introductory splash panel and the broader v1 presentation.

## 9. Implications for Drafting and Implementation

The immediate task is not to produce a comprehensive research paper about the Societies exploration.

It is to write a small amount of accurately framed explanatory text that supports the purposes of the *Using EDOPS* page.

Recommended priorities are:

### Priority 1: Establish the overall framing

Revise the opening splash panel to state clearly that the examples illustrate possible uses of environmental signatures rather than completed research findings.

This should be done before investing heavily in separate explanations for individual examples.

### Priority 2: Review the navigation descriptions

Ensure that each example is introduced in language that communicates its characteristic use of EDOPS.

Question-oriented descriptions are appropriate where they invite inquiry rather than imply proven results.

The navigation should convey variety without overpromising analytical conclusions.

### Priority 3: Revise the Societies introductory explanation

The Societies panel should explain the available cultural trait selection, geographic distribution, environmental scans, and language-family interaction.

It should present these as exploratory affordances.

The explanation should make the role of EDOPS signatures explicit.

### Priority 4: Consider an optional Societies methodology modal

A modal could provide more detailed context for interested visitors, including:

- The original motivation for comparing environmental characteristics and cultural traits.
- The use of D-PLACE / Ethnographic Atlas variables.
- The association of societies with basin-based environmental signatures.
- The interpretation of environmental distribution displays.
- The addition of language family in response to Galton's problem.
- The limits of visual comparison for distinguishing environmental, spatial, linguistic, and historical explanations.
- A reference to Botero et al. (2014) as a rigorous investigation of a related question.

This modal should not become a full narrative of the development process unless that is independently desirable.

### Priority 5: Apply consistent framing to the remaining examples

African Regions, Pueblo, and WHG should be reviewed with the same distinction in mind: what the example demonstrates about the use of signatures versus what substantive research claims, if any, it can support.

Their explanations should be grounded in the actual implementations and development records.

### Priority 6: Preserve the possibility of richer visual communication

The animated explanation concept can be developed separately, potentially providing a more immediate and engaging introduction to environmental signatures than prose alone.

It should complement rather than replace accurate textual descriptions and methodological documentation.

## 10. A Note on AI-Assisted Documentation

The discussion began with a question about the intellectual legitimacy of asking Claude to draft project prose from accumulated development context.

This is relevant to the present handoff because Claude has participated extensively in the development of EDOPS, and the project maintains session records, daily logs, work orders, code comments, and other documentation.

These materials can provide a valuable basis for reconstructing the purposes and decisions behind individual demonstrations.

However, the drafting process should distinguish between documented motivations, implemented functionality, observations actually made during exploration, and interpretations that a language model might plausibly propose.

In particular, an LLM should not supply apparent research conclusions merely to make an explanatory account more complete or persuasive.

The purpose of AI-assisted drafting here is to provide a useful first formulation of material already developed and discussed, with subsequent human review and editorial judgment.

The present document is itself a synthesis of a sustained conversation in which the intended framing of the *Using EDOPS* page became clearer.

The role of AI in the wider development of EDOPS is substantial and includes conceptual, methodological, educational, and technical assistance. That broader history is important but need not be foregrounded in the *Using EDOPS* introductory material, whose immediate purpose is to explain the service and its possible applications.

## 11. Central Conclusions

The most important conclusions from the discussion are these.

**EDOPS is fundamentally a service for generating and exposing structured environmental descriptions of places.** Its principal contribution is the environmental signature and the infrastructure that makes signatures accessible.

**The *Using EDOPS* page demonstrates the utility of that service.** It is not a collection of completed scientific studies.

**The existing examples represent actual exploratory applications.** They provide windows into possible uses of environmental signatures, but they do not define the limits of the service.

**The Societies exploration should remain an exploration.** Its value lies in showing how environmental signatures can be brought together with cultural and linguistic data and examined interactively. It need not be elevated into a rigorous investigation of environmental explanations for religious beliefs.

**Relevant scholarship should inform the framing without overwhelming it.** Botero et al. (2014) is particularly relevant to the Societies example, but the EDOPS demonstration should neither claim to replicate nor improve upon that research.

**The opening splash panel should establish these expectations for the whole page.** Doing so allows individual examples to remain approachable and visually focused while preserving appropriate methodological modesty.

**The desired outcome is that researchers recognize possibilities for their own work.** The page should encourage them to imagine how the signatures might be used in settings and investigations beyond the developer's own examples.

## 12. Final Framing

The *Using EDOPS* page occupies an important position between the technical infrastructure of EDOPS and the many possible research inquiries that might make use of it.

The project does not claim to explain the relationships between environment, culture, and history.

It provides environmental representations that can be brought into such investigations.

The examples are deliberately situated near this boundary. Some enrich the description of places; others begin to explore comparisons and possible associations. None should be mistaken for a completed disciplinary investigation merely because it raises a substantive research question.

The task for v1 is to make this distinction clear without diminishing the work, overstating its findings, or burdening the visitor with excessive methodological explanation.

A successful *Using EDOPS* page will leave visitors with an understanding of what environmental signatures are, evidence of several ways they can be used, and an invitation to consider what they might make possible in their own research.

**EDOPS provides the environmental information. The examples open windows onto possible uses. The questions and investigations that follow belong to the people who take the signatures further.**

