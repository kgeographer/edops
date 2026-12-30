# Brief: the last three sections of the Societies page

For a writing session in Opus desktop. Attach `app/content/using/societies.md` (the page as it stands) with this brief.

## The page

"Societies and Environment" is one of the Using EDOPS pages (`/using/societies`). Each page is a short narrative account of one study: the question, background and goals, the steps taken, then what it suggests, how to try it, and sources. The Societies page describes the Societies demonstrator (`/demonstrators/societies`), the D-PLACE panel built for v0.4 and carried into v1.

The first three sections and four figures are done. Three sections remain, each holding a one-line placeholder:

1. **What it suggests, and what it can't.** The honest reading: what the data fits, what it doesn't settle, and what would be needed to go further. This is where "not finished research" is made concrete.
2. **Try it.** Where a reader can do this themselves: the demonstrator, the Dashboard with a permalink, or the API, with the request used.
3. **Sources.** The citations and the datasets named.

## House style

- Plain Markdown. No first person in the narrative. American spelling.
- Plain, direct wording for an academic reader; no promotional tone.
- Measurement kept apart from judgment: say what was observed, then what it might mean, and mark the second as interpretation.
- Results are necessary-not-sufficient evidence of correspondence, never causal claims.
- Links off the site open in a new tab automatically; write ordinary Markdown links.

## Material the sections can draw on

Facts below are from the page itself, the v0.4 documentation and the EDA findings. Anything not here should be checked against the live demonstrator before it goes in.

**What the instrument showed** (stated on the page):
- Climate envelope (Dominant subsistence, EA042): fishing skews cool and wet; pastoralism warm and dry. Expected, and that was the point: a check on the data before asking anything harder.
- Language family: 47% of societies whose dominant subsistence is pastoralism speak Afro-Asiatic languages. Many families are tightly clustered in space (Afro-Asiatic), some not (Nilotic). Language was introduced as a handle on Galton's problem.
- Ecoregions: pastoralism is most prevalent in the Sahelian Acacia savanna (11 societies) and the South Sahara desert (8).
- Environment scan (High gods, EA034): only "Active, supporting morality" departs clearly from a uniform distribution, tending toward arid, seasonal and, less strongly, warm settings.
- Isolates: societies holding a value with no close relatives, nearby neighbors or environmental twins that share it; the cases descent, proximity and environment together leave unexplained.

**Limits worth naming** (from the documentation and findings):
- The data describe societies mostly at their "ethnographic present" (focal years 1850–1940), while BasinATLAS values are a recent baseline (climate normals, contemporary land cover), not historical conditions.
- 87% of the 1,291 Ethnographic Atlas societies are joined to an EDOPS basin signature; the other 13%, mostly islands and coastal locations, have none.
- Sampling bias (EDA finding F6.1, `documentation/EDOPS_eda_findings.md`): D-PLACE over-samples tropical wet mountains (21.6% of societies against 5.9% of basins, 3.65×); cold and arid settings are severely under-sampled (Arctic highland 0.01×, hyperarid desert 0.11×, cold boreal 0.16×). This bounds what any correspondence claim can say, and bears directly on the arid-leaning high gods result.
- Each value is a basin aggregate (Level 08, average about 708 sq km); it describes the basin, not the society's precise location.
- The confirmatory/exploratory split is deliberate: EA042 tests an expected relationship; EA034 scans with no predicted axis, so a pattern found there is a lead, not a finding.
- A related targeted analysis (project summary §3.5, `documentation/EDOP_summary_v04.md`) found a predicted attenuation of a trait-environment association under stricter control of relatedness and geography did not hold; the association strengthened instead. Evidence the instrument can contradict expectation as well as confirm it.
- Galton's problem is handled only descriptively here (the language filter, the Isolates ranking), not by a phylogenetic or spatial statistical control.

**For Try it:**
- The demonstrator: `/demonstrators/societies` (already linked in Background and goals).
- Whether a Dashboard permalink or an API request fits this page is Karl's call: the Dashboard works per place, not per trait. One option is a link to the signature of one society's basin, for example a pastoralist society named on the Isolates or ecoregion lists, via `/dashboard?lat=…&lon=…&name=…` or `/api/signature?scope=basin&lat=…&lon=…`. Coordinates must come from the demonstrator or the D-PLACE record, not from memory.

**For Sources:**
- Kirby, K. R., Gray, R. D., Greenhill, S. J., Jordan, F. M., Gomes-Ng, S., Bibiko, H.-J., et al. (2016). D-PLACE: A Global Database of Cultural, Linguistic and Environmental Diversity. *PLoS ONE* 11(7): e0158391. https://doi.org/10.1371/journal.pone.0158391
- Murdock, G. P., Textor, R., Barry, H., III, White, D. R., Gray, J. P., & Divale, W. T. (2025). D-PLACE dataset derived from Murdock et al. 1999 "Ethnographic Atlas" (v3.2.1) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.17602181
- Linke, S., Lehner, B., Ouellet Dallaire, C., et al. (2019). Global hydro-environmental sub-basin and river reach characteristics at high spatial resolution. *Scientific Data* 6: 283. https://doi.org/10.1038/s41597-019-0300-6 (BasinATLAS)
- One Earth Bioregions: https://www.oneearth.org/bioregions/ (the ecoregion and realm framework)
- Glottolog (language family names in the donut); add its citation if the page names it.
- Optionally Galton's problem, if a reference is wanted (for example Mace and Pagel 1994, or Naroll 1965); check the citation before use.

## What to hand back

Markdown for the three sections, ready to paste in place of the placeholders, under the existing `##` headings.
