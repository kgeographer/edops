# Using EDOPS: handoff (12 Dec 2026)

Context for a new conversation that covers only the Using EDOPS page: its restructure into illustrated narratives plus a Demonstrators page, and the raw material gathered for each narrative. The WHG profile deliverable has its own handoff (`../whgmodal/whgm_handoff_12Dec.md`); other threads (licensing, the v1 plan) belong elsewhere.

Repo: `/Users/karlg/Documents/repos/_edops`. Karl reviews all writes and does merges and deploys. The repo is public, so drafts must be publishable as they stand.

## Where things are

| File | What it holds |
|---|---|
| `docs/edop/_v1/using/UsingEDOPS_strategy.md` | The main document. Started 19 Nov as a framing and communication strategy; sections 5.1–5.5 expanded 5–7 Dec as raw material for the narratives. About 64 KB. |
| `docs/edop/_v1/using/african_regions_images/` | Nine slides from the Braga talk (06–14) with a README. File numbers are PDF page numbers of `braga_8min_expanded.pdf`. |
| `docs/edop/_v1/writing_list_flight.md` | Writing list made before the flight. Section B: drafts for the current `using.html` texts, now superseded in part; they become the narratives' teasers. Section G: the narrative structure and skeletons G1–G6. |
| `docs/edop/_v1/rubrics/Pueblo_notes.md` | 19 Nov reasoning on Pueblo as a known-answer test (which parts confirm, which test). |
| `articles/Lovejoy_etal_defining-regions-of-pre-colonial-africa.pdf` | The African Regions source article. |
| `EDOP_summary_20260909.pdf` (project file) | Source of the Northern Song triptych figure. |
| `app/templates/using.html` | The current Using page: tiles with questions and short intros (texts quoted in writing list section B). |

## The decision of 7 Dec: narratives and Demonstrators

The Using page as it stands mixes two things: examples that tell a story and embedded interactive tools. That made it hard to say what the page is for. The decision:

- **Using EDOPS** becomes one card per example, each with a teaser of two or three sentences. A card opens an **illustrated narrative**: text and screenshots (later perhaps video) that a visitor scrolls through and reads.
- **Each narrative opens with a prominent link to its demonstrator**, where it has one ("Explore the tool used here").
- **Demonstrators** is a separate page and header item offering the interactive tools on their own: Societies and African Regions for now. The embedded versions already exist at `/using/societies` and `/using/africa`.
- **Northern Song** was added as a narrative.

**Still open:**
- Where the narratives live: markdown pages in the docs site (easiest to write and keep) or pages in the app.
- Header order, for example Home, Dashboard, Using EDOPS, Demonstrators, Data Explorer.
- A work order for CC to restructure the page. Not written yet.

## The framing (strategy sections 1–4, 6–9)

The central line, from section 1: the Using EDOPS page demonstrates possible uses of environmental signatures as research resources. Its examples are exploratory applications, not completed research or established findings. The page should invite researchers (notably at the proposed mid-February Pittsburgh meeting, dates not yet confirmed) to imagine uses of their own, not to judge the examples as finished disciplinary research.

Other sections, unchanged since 19 Nov and to revisit when writing:
- Section 4: the Societies exploration (high gods, language families and Galton's problem, Botero et al. 2014), and how to characterize it.
- Section 6: the introductory splash panel, with candidate text.
- Section 7: communication strategy for v1.
- Section 8: a possible visual explanation of EDOPS.
- Section 9: drafting priorities.

## The narrative skeleton (writing list, section G)

Every narrative follows the same headings, taken from strategy section 4.4:

1. **The question**, in a sentence or two.
2. **What was brought together:** which data, joined how, to EDOPS's signatures.
3. **What the screens show:** one beat per screenshot.
4. **What it suggests, and what it can't establish:** stated plainly, not apologetically.
5. **Try it:** the demonstrator link, and what to try first.

## The six narratives: state of the material

The writing list's section G has a draft teaser, the screenshots and the beats for each. The strategy document has the longer raw material where noted.

### G1. Societies
- **Material:** strategy section 4, written 19 Nov.
- **Teaser:** draft in G1.
- **Beats:** subsistence follows climate closely (the expected case, a check on the instrument); high gods much less so; the language-family subset and Galton's problem; Botero et al. (2014) as a rigorous treatment of a related question.
- **Limits:** visual comparison, not a test. Stays "a pilot exploration; no conclusions are published".
- **Demonstrator:** Societies.

### G2. African Regions
- **Material:** strategy section 5.2, expanded 5–6 Dec.
  - The regionalization and its authors: Lovejoy et al. 2021, 34 subregions, the Vanderbilt connection, the WHG dataset.
  - How Karl came to it.
  - The 8-minute Braga talk of 23 Sep, as a storyline, with Paasi on regions confirmed.
  - What the panel does and shows, and the talk's reception.
  - Framing for the narrative.
- **Images:** slides 06–14 in `african_regions_images/`. They cover the WHG dataset, the article's definition and evidence, the panel at rest, aridity and rivers, elevation in the western savanna, aridity with societies, Banda and the rainforest, "otiose" defined, and all otiose societies.
- **Demonstrator:** African Regions.

### G3. The Sahel line (draws on both tools)
- **Material:** Karl's note, kept in strategy section 5.2.
- **The observation:** in Societies, societies with "active, supporting morality" high gods (EA034) don't extend south of the Sahel. In African Regions, the aridity border is stark at the same line.
- **A reading:** Islam spread along trade routes, and the wetter forest belt with its tsetse fly, a second-order environmental factor, held back both the trade and the religion.
- **Limits:** two lines coinciding prompts a historical explanation without supplying one; the explanation comes from historians of the region.
- **Demonstrators:** both.

### G4. Pueblo
- **Material:** strategy section 5.3, expanded 7 Dec.
  - What the example is: a known-answer test.
  - Karl's connection: Santa Fe, the Four Corners, the Hopi mesas, where people stayed and call on katsinas for rain.
  - A working summary of the research: tens of thousands left the Mesa Verde region by c. 1280; the Great Drought of 1276–1299; the earlier 1130–1180 drought and Chaco's decline; drought as one factor among social, political and religious ones (Glowacki 2015); migration to the northern Rio Grande and Tewa origins (Ortman 2012); the katsina cult (Adams 1991).
  - What EDOPS can show. LBDA drought confirms the data are served correctly, since it comes from the same tree rings as the literature. The water routing is the independent test: Rio Grande snowmelt against local rain in the Four Corners.
  - What it hopes to demonstrate: whether EDOPS's data support a known historical and cultural process, without explaining it.
  - An optional closing beat on the Hopi mesas, posed as a question.
  - A reference list.
- **To decide:** Chaco or Mesa Verde as origin. "Chaco to the Rio Grande" runs two chapters together; the late-1200s migration was mainly from Mesa Verde.
- **To check, marked in the file:** the details of the Kohler, Varien and Wright volume and of Kohler 2014 on violence; Adams's dating of the katsina cult. Karl plans to read or skim the literature before writing.
- **Not built yet:**
  - Choose the origin and destination basins.
  - Look early at the water-routing measures for them.
  - Check whether LMR's 2° cells separate origin from destination.
- **Demonstrator:** none; link to the Dashboard with the place loaded.

### G5. WHG
- **Material:** strategy section 5.1, expanded 5 Dec, with figure tags.
- **Sections:**
  - What the example is.
  - Why a gazetteer wants environment (site and situation, beyond an ecoregion name).
  - What a profile says.
  - How it's written: templates and rules, no language model.
  - How WHG uses it.
  - What it demonstrates and its limits: it describes the geometry WHG sends; which place that is, is the gazetteer's question.
- **Screenshots:** a WHG place page with its Environment section (London, Missouri; Bangor, with GEDA charts), the API response, and a template view from the sample page.
- **Note:** the endpoint's current state is in the WHG handoff.

### G6. Northern Song
- **Material:** strategy section 5.4, written 7 Dec, plus the KG note in 5.5.
  - The "hero shot" that interested Ruth: a triptych of 962, 970 and 980 CE, aridity index by basin, the polity covering about 1,400, 2,600 and 4,200 basins.
  - Background and historical dates, marked "Karl to confirm".
- **The figure has a caption error:** the source caption says "an 18-year period in the 11th century", but the maps are dated 962–980, which is the 10th century.
- **The beat "And what was the climate doing then?":** the aridity values are modern (2008), so the maps show where the polity reached, not the climate of the time. LMR covers the period; GEDA begins in 1000 CE, so it does not reach the 960s.
- **Also in the section:** how to recreate the maps now (the Dashboard's polity path, Cliopatria boundaries).
- **Demonstrator:** the Dashboard (polities).

### Section 5.5, a range of applications
Section 5.5 holds a table of example types, with the row "Northern Song | Mapping a polity's environment as its territory changes over time" added.

## Related loose ends from the writing list

- **Section B** has draft texts for the current `using.html`: tile questions, overview, and one-line intros for Societies, African Regions, Pueblo and WHG. The WHG one is out of date now that WHG carries profiles. These become the narratives' teasers.
- **Section A:** the splash page (`edops.html`): lead, tiles, footer, and a stale About modal.
- **Section D4, for CC:** the Dashboard Profile tab still says "a few places so far".

## Suggested next steps

1. Decide where the narratives live and the header order.
2. Write a work order for CC: the Demonstrators page, and narrative cards replacing the current tiles.
3. Draft one narrative end to end as a pattern. African Regions has the most material and images ready; WHG is the most current.
4. Pueblo after the reading; Northern Song after confirming dates and fixing the caption.
