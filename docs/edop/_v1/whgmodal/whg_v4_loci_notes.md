# WHG v4 places and loci: notes for the /whgmodal design

20 Nov 2026, from discussion between Karl and Opus after Stephen's email of 20 Nov. Thinking to come back to in December; not decisions.

## What Stephen told us

- WHG v4 is being built inside the live v3 site as beta features for `beta_tester` users; full release early 2027. No rush on EDOPS integration: the buttons can stay hidden until the service is ready.
- In v4 a **place** is one gazetteer's set of attestations about a spatial entity. A **locus** is a cluster of places sharing a dynamic set of similarities, defined by a search recipe.
- So EDOPS requests from search results send a locus as an **unfixed hull** (usually tight). A request from a contributed place sends a **fixed set of geometries** (usually one), often not the same set as another place attested `sameAs`.
- His questions: would splitting requests into facets (each a user click) gain efficiency; could EDOPS cache basin-overlap work from a first call; (a) is a dedicated `/whgmodal` endpoint needed, or would the public API do; (b) would EDOPS still need its caches; could multi-basin merging be done in the user's browser, letting users examine each basin individually?

## Karl's observation

Until a few days ago Karl imagined `/whgmodal` as a separate endpoint tuned to whatever WHG wanted, partly on the expectation that WHG would not want to do much parsing of a payload. Stephen is in fact willing to take an elaborate payload, including several time series, and build his presentation from it. That is a good development: more of the presentation can live on WHG's side.

## The reframing

What arrives at EDOPS is one of three things: a point (a place with one geometry); a small set of geometries (a place with several); a hull (a locus). The profile generator assumes the first. The core design question for `/whgmodal` is what EDOPS returns for the second and third.

## A candidate answer: per-basin results, merged in the browser

- A tight hull usually touches one to three Level 6 basins. EDOPS returns those basins, each with its share of the hull and its own persisted profile and signature; WHG shows them one by one or side by side.
- This avoids prose for blended multi-basin areas (not built, and hard to do well), uses the per-basin profile store as planned, and keeps the principle of not hiding heterogeneity behind a mean.
- A single point: one basin, with the place statements (point elevation, the point's ecoregion, rivers). A hull or set: place statements dropped or taken at the centroid; the basin profiles carry the rest.

## Stephen's other questions

- **Facets:** little gain in general. One split is natural: a core call (profile and bands A to E, fast, from the store) and a temporal call (series for the record's years, only when the user opens it). Band T is the costly part.
- **Dedicated endpoint or public API:** `/whgmodal`'s distinct content is the profile prose and a payload shaped for WHG. The alternative is a public profile route (one exists internally, `/api/profile`) with WHG assembling the rest from existing calls: less EDOPS code, more WHG code, and several contracts to keep stable instead of one. Given Stephen's willingness to parse, this option is stronger than it looked. Not decided.
- **Caching basin overlaps:** resolving a point or hull to basins takes milliseconds with the spatial index; the profile store is the cache that matters, and nginx already caches API responses.

## Related

- Payload proposal: WHG repo, `developer/edops-whgmodal-payload-proposal.md`.
- Karl's email of 20 Nov and Stephen's reply: `stephen_messages.txt`.
- Draft reply to the payload proposal, with points collected for the next message: `whgmodal_reply-to-stephen_draft.md`.
- Profile store design: `../dashboard/profile-store-design-fable.md`.
- Correction to Karl's 20 Nov email: "a few days" for Level 8 was the as-built estimate; the set-wise build was estimated at about a day. Level 8 is a Stretch item.
