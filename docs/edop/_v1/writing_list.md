# Text to write: a list for offline work

7 Dec 2026, compiled by Opus for Karl's flight. Every piece of site text that is marked as a placeholder, is out of date, or is waiting for Karl's wording, with where it lives and what it's for. Where it helps there is a draft to cut from; drafts are "checklists in sentence form", not copy. Write directly into this file; CC can carry the finished text into the templates.

Placeholders in the templates are marked with class `ph` or `ph-inline` (yellow on the alpha). Line numbers are as of 7 Dec.

---

## A. Splash page (`app/templates/edops.html`)

### A1. Lead paragraph (line 61), under "Environmental Dimensions of Place Service"

Current:
> EDOPS generates structured environmental profiles ("signatures") for any location on Earth, derived from global datasets aggregated to hydrological basins at multiple scales.

Then (not marked, but part of the same lead): "A request can name a settlement, resolved to its containing basin or to a multi-basin neighborhood, or a polity or regional boundary at a given date, resolved to the set of basins it encloses."

Note: "profiles" here means signatures, but "profile" is now the prose. Purpose (your 15 Nov notes): say what EDOPS is (an aggregator of environmental data from sources with global and/or regional coverage, some reaching back into the past) and what it's good for, so a visitor clicks something.

Draft:
> EDOPS describes the environment of any place on land: its climate, water, terrain, soils and land cover, and where the data reach back, how drought and land use changed over time. It gathers global and regional datasets onto river basins, and returns them as a signature (all the values, for analysis) and a profile (a short description in words).
>
> Name a settlement, or a polity at a given date, and see what the sources say about it.

### A2. The three tile captions (lines 93, 99, 105)

Current: "Dashboard: look up the environmental signature of any place" / "Using EDOPS: worked examples of environment and history" / "Data Explorer: browse the underlying datasets on a map".

Draft (only if you want them shorter or warmer; the current ones are serviceable):
> Dashboard: a place's environment, in words and numbers
> Using EDOPS: environment and history, worked through
> Data Explorer: the datasets themselves, on a map

### A3. Footer (line 110)

Current: "EDOPS is a research prototype, a product of Computing Place. Comments and use cases welcome — contact."

Probably fine as is. Decide whether "prototype" still fits for v1.

### A4. "About the project" modal (same file): out of date

Current text says "the three pages of this web platform developed so far: Sandbox, Workbench, and Data Explorer", "now at v0.4", "undertaken in 2026" (Computing Place began earlier), and has a typo ("could made be more broadly useful").

Draft:
> The Environmental Dimensions of Place Service (EDOPS) assembles environmental data for any place on land and delivers it through an API and this site: the Dashboard, Using EDOPS and the Data Explorer. The [documentation] describes each.
>
> EDOPS is one component of [Computing Place], an independent research program of geographer Karl Grossner. It began as the environmental instrument for a sister component, Cultural Dimensions of Place (CDOP), which looks for correspondences between cultural practices and environmental settings. It has since proved useful more widely, for historical and social-science research and for teaching, and the World Historical Gazetteer now draws environmental profiles from it.
>
> The [Institute for Spatial History Innovation (ISHI)] at the University of Pittsburgh is a development partner.

Decide: say "v1" anywhere? Mention WHG here?

---

## B. Using EDOPS (`app/templates/using.html`)

> **Superseded in part (7 Dec):** Using EDOPS is to become a set of illustrated narratives, with the interactive tools on a separate Demonstrators page. See section G. The texts below become the narratives' teasers.

### B1. Tile questions (lines 44–47)

Current:
- Societies: "Do environments line up with how societies live and what they believe?"
- African Regions: "How do Africa's pre-colonial regions differ in environment?"
- Pueblo: "Does the environment help explain the Chaco to Rio Grande movement?"
- WHG: "What can be said, by rule, about a place's environment?"

These read well. Possible change for WHG, now that WHG uses EDOPS: "How does a gazetteer describe a place's environment?"

### B2. Overview (lines 56–57)

Current:
> EDOPS describes the environment of a place, past and present, from global datasets. These worked examples show it supporting reasoning about history. The same data is also available as raw numbers for computational work, and as a source for other tools.
> Choose an example on the left.

Note: "global datasets" now undersells the regional atlases (GEDA, LBDA). Draft:
> EDOPS describes the environment of a place, past and present, from global and regional datasets. These examples show it in use: testing a question about history, comparing regions, describing a place for a gazetteer. The same data is available as raw numbers for computational work, and as a source for other tools.

### B3. Societies intro (lines 62–63)

Current: "Societies: for 1,291 societies coded in the Ethnographic Atlas, how a trait such as subsistence or belief in high gods relates to the environment of the place. A pilot exploration; no conclusions are published."

Fine as a one-liner. Decide whether to say what a visitor should look at first.

### B4. African Regions intro (line 68)

Current: "African Regions: the environmental signature of Africa's pre-colonial regions, and how distinctive each is."

Missing: whose regions (Lovejoy et al. 2021, 34 subregions). Draft:
> African Regions: the 34 pre-colonial subregions of Lovejoy et al. (2021), each described by the environment of its basins, and how distinctive each is.

### B5. Pueblo (line 76)

Current: "The question: whether the movement of people from Chaco Canyon to the Rio Grande is explained in part by the environmental evidence EDOPS holds, such as changes in drought and in land use over the period."

Holds until the example is built. Possible addition, since LBDA now covers the region: "Drought from the Living Blended Drought Atlas (LBDA) now reaches back over the whole period."

### B6. WHG (line 81): out of date

Current: "WHG: the World Historical Gazetteer's place pages could carry a short environmental profile of each place. These are ten sample profiles."

WHG's place pages now do carry profiles (beta). Draft:
> WHG: the World Historical Gazetteer's place pages now carry an environmental profile from EDOPS (in WHG's beta). Below are ten sample profiles, with a view showing which template line the rules chose for each statement.

---

## C. The WHG sample panel (`app/templates/_profiles_panel.html`), marked "Draft wording"

### C1. Intro (lines 6–10)

Current (draft):
> This is a sample of the environmental profile a place portal could carry. Each profile was generated ahead of time, by fixed rules, from global datasets; no one wrote it by hand and no language model wrote it. The text of each statement comes from a template, and the rules choose which statements are true of the place.
>
> How to read a profile. Setting describes the place itself. The other sections describe the drainage basin that contains it, and say so. A statement appears only where the data support it; silence is deliberate.

Notes: "could carry" is now "carries"; profiles are now written on request (from facts stored per basin), not "ahead of time"; Surroundings describes neighbouring basins. Draft:
> These are samples of the environmental profile that EDOPS writes for any place on land, and that WHG's place pages show. Fixed rules write each profile from data, on request; no one writes it by hand and no language model is involved. Each statement comes from a template, and the rules choose which statements are true of the place.
>
> How to read a profile. Setting describes the place itself. The other sections describe the river basin that contains it, or the basins around it, and say so. A statement appears only where the data support it; silence is deliberate.

### C2. Chart caption (line 113)

Current (draft): "a place portal can draw a chart like this from the 24 monthly values, which a data call would return with their units."

Draft: "WHG and other callers can draw a chart like this from the profile's monthly values (12 for rainfall, 12 for temperature), which come with their units."

---

## D. Dashboard (`app/templates/dashboard.html`)

### D1. Time series tab (line 733)

Current: "Coming soon. This tool is not built yet. Planned: choose the variables and a span of years; charts of the variables, aligned on one time axis; download of the raw numbers; comparison of two places. A long Band T span, which is slow to compute and hard to read as a table, will point here."

Fine until the tool exists.

### D2. Band T notes for GEDA and LBDA (lines 3201–3277)

These explain each atlas's index, the band, clipped spans, coverage and few-cell cases. They are marked as placeholders but read well. A read-through only: are they accurate and short enough? Two to check:
- "Summer (June–August) drought, as a standard score (scPDSI z-score)… how unusual that summer was for each 0.5° cell against its own 1000–2020 record. Positive is wetter than usual, negative drier. Not Palmer drought categories."
- "GEDA and LMR are independent reconstructions; where they differ, neither is wrong, and they are not one answer to be reconciled."

### D3. Moved point (line 3479)

Current: "This point lies outside the basin data, so the signature is for the nearest basin, N m away." Fine.

### D4. For CC, not for writing: the Profile tab is out of date

The tab still says "Profiles cover single-basin queries at Level 06 for a few places so far" and shows a placeholder. Since WO-04 every Level 6 basin has a profile, so the tab could show one for any single-basin Level 06 query. A task for CC.

---

## E. Licensing page statement (`docsite/licensing.md`)

Current draft:
> EDOPS's own contribution — its derived values, profile text and response structure — is licensed CC BY-NC 4.0. Two exceptions: values derived from sources under the Open Database License (BasinATLAS soil texture and organic carbon, road density if served, and OpenStreetMap river names) are available under ODbL 1.0. Data from third-party sources remain under their own licences, listed with each response in its `sources` block.

Also to decide: the code licence (all rights reserved with a public repo, or PolyForm Strict).

---

## F. Larger writing, not for this flight unless you want it

- The v1 documentation home (`docsite/index.md`), still the 0.4 text.
- Guides for the Dashboard and Using EDOPS (the help buttons show the docs home for now).
- The roadmap document, which comes from the harvest of the deferred register and the "Needs attention" lists.
- Profile template wording: waits on Pitt's review. One known gap: Coast and reach opens "Its basin touches the sea", with nothing for "Its" to refer to.

---

## G. Using EDOPS as illustrated narratives (decided 7 Dec)

### The structure

- **Using EDOPS:** one card per example, each with a teaser of two or three sentences. A card opens an illustrated narrative: text and screenshots (and later perhaps a video) that a visitor scrolls through and reads.
- **Each narrative** opens with a prominent link to the demonstrator it was built with, where there is one ("Explore the tool used here").
- **Demonstrators:** a page (and a header item) offering the interactive tools on their own: Societies and African Regions for now. The embedded versions exist already (`/using/societies`, `/using/africa`).
- Open: where the narratives live (markdown pages in the docs site, easiest to write and to keep; or pages in the app), and the header order (for example Home, Dashboard, Using EDOPS, Demonstrators, Data Explorer).

### A skeleton for every narrative

The strategy document's four points (section 4.4), as headings to write under:

1. **The question:** what someone might want to know, in a sentence or two.
2. **What was brought together:** which data, joined how, to EDOPS's signatures.
3. **What the screens show:** a walk through the screenshots, one beat per screenshot.
4. **What it suggests, and what it can't establish:** the questions it opens, and its limits, stated plainly but not apologetically.
5. **Try it:** the demonstrator link, and what to try first.

The narratives below are listed with a draft teaser, the screenshots to take and the beats. All teasers are drafts to cut from.

### G1. Societies

Teaser:
> For 1,291 societies in the Ethnographic Atlas, does how a society lives, or what it believes, line up with its environment? EDOPS joins each society to its basin's environmental signature, and lets you look.

Screenshots: the map of societies coloured by subsistence; the climate envelope for one trait value; ecoregions by realm; the High Gods view; a language-family subset.
Beats: subsistence follows climate closely (the expected case, a check on the instrument); high gods much less so; the language-family subset and why it matters (Galton's problem); a pointer to Botero et al. (2014) as a rigorous treatment of a related question.
Limits: visual comparison, not a test; spatial, linguistic and historical explanations aren't separated; "a pilot exploration; no conclusions are published".
Demonstrator: Societies.

### G2. African Regions

Teaser:
> How environmentally distinct are Africa's pre-colonial regions? The 34 subregions of Lovejoy et al. (2021), each described by the environment of its basins.

Screenshots: the regions with a variable painted at Level 6 and Level 8; one region's panel with its Lovejoy description; a comparison of two regions; the D-PLACE societies layer.
Beats: what a region's signature is (basins, not an average); which regions stand out, and on what; how the picture changes with basin grain.
Limits: describes regions as drawn by others; doesn't judge where their boundaries should be.
Demonstrator: African Regions.

### G3. The Sahel line (draws on both tools)

Teaser:
> Belief in moralizing high gods stops abruptly at the Sahel. Two EDOPS tools show the line from two sides: in the societies, and in the land.

Karl's thread (strategy, section 5.2): in Societies, societies with "active, supporting morality" high gods (EA034) don't extend south of the Sahel; in African Regions, the aridity border is stark at the same line. A reading: the spread of Islam followed trade, and the wetter forest belt and its tsetse fly, a second-order environmental factor, held back both the trade and the religion.
Screenshots: Societies with High Gods selected, zoomed to West Africa; African Regions with aridity painted; the two side by side.
Limits: the coincidence of two lines is a prompt for historical explanation, not one; the explanation comes from historians of the region, and EDOPS supplies the environmental side.
Demonstrators: both.

### G4. Pueblo

Teaser:
> Between the 12th and 14th centuries, people left Chaco Canyon and the Four Corners for the Rio Grande. Does the environmental evidence EDOPS holds help explain the move?

A known-answer test: the climate story is well studied, so the narrative also shows whether EDOPS's signatures agree with what is already known (`rubrics/Pueblo_notes.md`).
Screenshots: the Dashboard for Chaco Canyon and for a Rio Grande site; Band T with LBDA drought over the period; HYDE land use.
Beats: origin and destination compared; drought before and during the move; what agrees with the literature, and what doesn't.
Limits: environment as part of an explanation, not the explanation; EDOPS's sources may overlap the studies'.
Demonstrator: none; the Dashboard is the tool, so link to it with Chaco Canyon loaded.
Not built yet: needs the work in the January plan.

### G5. WHG

Teaser:
> The World Historical Gazetteer's place pages now carry an environmental profile from EDOPS: a short description of a place's setting, written by rule from data.

Screenshots: a WHG place page with its Environment section (London, Missouri; Bangor, with GEDA charts); the same profile from the API; a template view from the sample page.
Beats: why a gazetteer wants environment (site and situation, beyond an ecoregion name); how the profile is written (templates and rules, no language model); place and basin kept distinct; a locus and Level 8.
Limits: describes the geometry WHG sends; which place that is, is the gazetteer's question.
Links: WHG's dev site; the ten sample profiles.

### G6. Northern Song

Teaser:
> In under two decades, the Northern Song state expanded into markedly less arid territory. Shown with Cliopatria's boundaries over time and EDOPS's aridity by basin.

The "hero shot" that interested Ruth (strategy, section 5.4, and the KG note in 5.5). The source figure is in `EDOP_summary_20260909.pdf`: three maps, 962, 970 and 980 CE, aridity index by basin.
Check before writing: that figure's caption says "an 18-year period in the 11th century", but its maps are dated 962–980, which is the 10th century.
Screenshots: the three time slices; the Dashboard's polity path for Northern Song at one date.
Beats: what a polity's signature is (all its basins, at a date); how the expansion changes the polity's environmental profile; a note that the aridity data are modern (2008), so this shows where the polity reached, not the climate of the time.
Limits: the aridity values are present-day; correlation with expansion isn't a cause.
Demonstrator: the Dashboard (polities).
