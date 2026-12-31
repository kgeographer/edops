# World Historical Gazetteer

## The request

[World Historical Gazetteer](https://whgazetteer.org) (WHG) is an open gazetteer of historical places, linking place records contributed by many research projects into a single index. For years its place pages said little about a place's physical setting beyond the name of its ecoregion, a recurring topic between the project's principal investigator and its developers. A better environmental description for those pages was one of two motivations for building EDOPS; the other was a rigorous instrument for research on culture and environment.

EDOPS has had a public signature endpoint (`/api/signature`) since its inception; its parameters and payloads have been refined as the core signature itself has grown. The prose description WHG needed is delivered by a second endpoint, the profile (`/api/profile`): an account a general reader can follow, for any place in the gazetteer, returned quickly enough to sit on a page. The two are now used in tandem in the v4 beta of the WHG Atlas, a new lens on WHG's gazetteer data within the WHG site, where a place page shows the profile as text and draws charts from the signature's values.

{figure 01: A WHG place page with EDOPS profile and charts}

{figures 02a=Profile 02b=Signature 02c=Charts: The Environment window's three tabs}

## Two endpoints, one source

The signature returns numbers: the values of the variables EDOPS holds for the basin containing a point, grouped in bands. The profile returns sentences, in eight short sections: Setting, Climate, Water, Land and geology, Land cover around 2000, Surroundings, Coast and reach, and About these figures.

The key design decision was that the profile be derived by rules from selected values of the signature, not written by hand or generated freely. Its wording lives as a template of sentence strings with slots (121 keyed strings in the current version, the 29th). The values each sentence needs are stored for every basin in the EDOPS database, at both of its levels (16,397 basins at Level 6 and 190,675 at Level 8), and are pulled at request time and matched to the appropriate strings.

The rules carry most of the complexity. A sentence often has several forms: with or without a place name, with or without a value the source lacks (no rock type mapped, open water). Comparisons with the surrounding basins state a count ("less precipitation than six of the nine basins around it") but never turn a tie into a rank. Rivers are named only when a name can be matched through Natural Earth, Wikidata and OpenStreetMap, and a nearer unnamed river is kept beside a farther named one. Each rule exists because some place, during testing, produced a sentence that was wrong or misleading.

## One point or many

The profile endpoint answers in two ways.

- **GET** takes one point and profiles the basin containing it.
- **POST** takes several points for one place. A gazetteer place often has several attestations, with coordinates that differ slightly or widely. EDOPS takes the most central of the points (the medoid) and profiles its basin. Points more than 5 km from it are set aside, and at most ten points, the nearest to it, are used. When the remaining points fall in other basins, a closing sentence names them and how their water relates to the profiled basin's: draining into it, receiving from it, or meeting it farther downstream.

Both accept a level (6 or 8). WHG calls Level 8, the finer of the two, and sends no place name, so its profiles read "This place sits at…". The handling of missing names and multiple points was designed for WHG's records; single points with names work just as well.

{figure 03: The points of one WHG place, the medoid, and the basins named (diagram)}

## Things to keep in mind

- **The points, not the place.** The profile describes the location it is sent. Which place a gazetteer record refers to, and where that place was, are questions for the gazetteer, not for EDOPS.
- **The basin, not the site.** Elevation and ecoregion under Setting are for the point itself; every other figure describes the basin that contains it.
- **Present-day values.** The profile draws on BasinATLAS and related datasets, which describe recent conditions (climate normals, land cover around 2000), not the place's historical setting.
- **Tied to current sources.** The profile's sections and sentences follow the sources EDOPS holds now. Adding a source means new rules, new sentences and possibly new sections, and a rebuild of the stored values.
- **For integrators.** The response carries each section both as plain text and as runs of text with links (to ecoregion pages, for instance), plus the monthly values and the sources used; how much of that to display is the client's choice. Wording can change between template versions, so a client should rely on the section structure rather than on particular sentences; each response states the template version it was written with (`template_version`).
- **Gaps in river naming.** Some rivers have a name but no line to measure against, and are not named in the text.

## Try it

- A profile for Tbilisi, formatted as on this page: [Examples](/using/whg?tab=examples&place=tbilisi). The same tab holds sample profiles for other places, at both levels.
- The same profile as the API returns it: [`/api/profile?lat=41.72&lon=44.79&level=8`](/api/profile?lat=41.72&lon=44.79&level=8)
- With a name, and with the generator's working: [`&name=Tbilisi&explain=true`](/api/profile?lat=41.72&lon=44.79&level=8&name=Tbilisi&explain=true)
- The signature for the same point: [`/api/signature?scope=basin&lat=41.72&lon=44.79&level=8`](/api/signature?scope=basin&lat=41.72&lon=44.79&level=8)
- Both endpoints, including the POST form with a worked example (Koblenz), in the [API reference](/api/schema).

## Sources

- World Historical Gazetteer: https://whgazetteer.org
- Linke, S., Lehner, B., Ouellet Dallaire, C., et al. (2019). Global hydro-environmental sub-basin and river reach characteristics at high spatial resolution. *Scientific Data* 6: 283. https://doi.org/10.1038/s41597-019-0300-6 (BasinATLAS)
- Dinerstein, E., Olson, D., Joshi, A., et al. (2017). An ecoregion-based approach to protecting half the terrestrial realm. *BioScience* 67(6): 534–545. https://doi.org/10.1093/biosci/bix014 (RESOLVE Ecoregions 2017, the ecoregion boundaries)
- One Earth: https://www.oneearth.org/ecoregions/ (the ecoregion pages the profile links to)
- Point elevation: the Mapzen terrain dataset (about 30 m), via OpenTopoData: https://www.opentopodata.org
- River names: Natural Earth, Wikidata, and OpenStreetMap (© OpenStreetMap contributors, ODbL)
- The full list of sources behind the profile: [Data sources](/docs/data-sources/)
