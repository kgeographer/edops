# Reply to Stephen on the whgmodal payload proposal: draft

Draft of 19 Nov 2026 (Opus), for Karl to cut. Answers Stephen's email of 19 Nov and `developer/edops-whgmodal-payload-proposal.md` in the WHG repo. Suggest cc Ruth.

---

**Subject:** Re: EDOPS in the WHG beta, and the payload proposal

Hi Stephen (cc Ruth),

That was quick! The beta modal looks good, and the payload proposal is a good working basis. It's close to what EDOPS already returns and to decisions made on this side: a scale on every section (place or whole basin), a `sources` list with reasons, caveats passed through unedited, rule-generated text labelled as such, and raw numbers for you to chart. Let's treat your document as the draft contract and refine it there.

One thing about order: the shape is yours and mine to settle, but what the profile says is still with Ruth and Palak, who have the sample profiles to review. So the sections are slots for now; their content waits on that.

Your questions:

1. **One `series` block per unit:** fine.
2. **Profile at Level 8:** for now, the Level 6 parent basin's profile, with its id, and the section scales saying so. I may generate Level 8 profiles later.
3. **`sources` on every response, including `no_basin`:** yes. The v1 code now gives a `reason` and the distance to the nearest basin when there is none; points within 5 km of a basin are moved to it, and the response says so (`point_moved`).
4. **Series for areas:** summaries only for now.
5. **A `citation` string:** yes, for EDOPS, along with each source's own citation, which EDOPS's source registry already holds.
6. **Logo and terms:** SVG attached. Terms below.

Two things EDOPS needs from the shape:

- **`series.timeline` should be a list keyed by source, not fixed LMR fields.** EDOPS now has regional drought atlases: GEDA (Eurasia, 1000–2020) is served, and LBDA (contiguous US, 0–2025) is coming. Each has its own index and units and must never be pooled with another. A list of series, each with its source id, variables, units, scale and caveats, lets a new source arrive without a schema change.
- **Records with several attestations.** Your beta sends a convex hull as an area. I'd like to think about this with you: one representative point, a centroid, or the set of basins the attestations fall in. The answer changes what the profile can say. Not urgent, but it belongs in the contract.

Smaller points: the version labels will change (the land-use data is HYDE 3.5, not 3.4, and `signature_version` will be 1.0 in v1), and a line on caching would help: EDOPS's server caches `/api/` responses for 6 hours.

**Terms.** EDOPS output combines sources that are free to use with attribution: GEDA, eVolv2k and Cliopatria under CC BY 4.0, BasinATLAS under CC BY 4.0, HYDE under CC BY 3.0, and NOAA's drought atlases with a citation request. EDOPS's own contribution (the profile text, derived values and structure) can be CC BY 4.0. The obligation that matters is carrying the source attributions, which is what the `sources` block and the citation strings are for. Suggested wording for the modal: "Environmental data from EDOPS (Environmental Dimensions of Place Service), Computing Place, Karl Grossner, CC BY 4.0, which draws on the sources listed." I'll confirm the details as the endpoint takes shape.

I'm away 22–30 November (Nepal) and will pick this up properly in early December. The v1 endpoint for you to test should be ready in January.

Best,
Karl

---

## Points for the next message (added 1 Dec 2026)

The draft above was largely overtaken by Karl's email of 20 Nov. Points collected since, for the next message to Stephen:

- **Long Band T spans.** WHG's client asks for Band T over a record's whole date span, clamped only to 0–1998 (`band_t_years` in `api/edop_client.py`), so a place attested from antiquity to the present gets about 2,000 years. The public API has no span limit; the Dashboard's span gates are in the page only. Size is modest: at Level 8, 31 KB for 100 years and 98 KB for 500 (whgm WO-01), so roughly 0.4 MB for 2,000 years (extrapolated). Time barely changes with span: about 0.65 s for a new place. EDOPS returns what is asked for; how WHG draws long series is WHG's to manage. Longer series belong in the planned place-specific Time series tool.

- **How the design came about, said openly.** The profile route was designed from Stephen's proposal on GitHub and a short, uninvited look at his code: his adapter (`api/edops_whgmodal.py`), which builds the modal from `/api/signature`, and his client (`api/edop_client.py`), which plans scope (concordance, locus, the 50 km rule). That is why EDOPS adds a profile route beside what he already calls instead of a dedicated `/whgmodal` endpoint. Say so plainly, as courtesy and transparency. The implementation is his; anything we offer about it is a suggestion.
- **An explainer for Stephen, after the alpha deploy.** A brief summary of what `/api/profile` returns, with one example response, ready for his Claude Code; what changed in `/api/signature` (GEDA and LBDA series, `sources`, the v1 error contract); open questions (locus, the 50 km threshold, long Band T spans, Level 8 profiles).

- **What EDOPS answers for (Karl's words, 3 Dec).** EDOPS responds to a geometry. Give it a point, one thing happens; give it an area, something else is done. It can say what basin(s) a lat/lon lies within and what basin(s) overlap an area, and what its data sources say about them. The semantics of what that geometry corresponds to (which place, town or province, which of several homonyms) are outside its control. For the API guide and the explainer: "EDOPS describes the environment of the coordinates or area it receives; it does not determine which place they represent." Optionally, Karl's experience of close homonyms (Poland, Chinese towns and provinces sharing names) as a question about how the locus recipe treats them.

## Notes for Karl (not for sending)

- **Licence, from the source registry** (`documentation/EDOPS_source_registry.yaml`): GEDA, eVolv2k, Cliopatria CC BY 4.0; HYDE 3.5 CC BY 3.0; LBDA a NOAA citation request; BasinATLAS "CC BY 4.0 (database as a whole); some attribute columns may be ODbL 1.0", not yet checked against the columns EDOPS serves; LMR has no licence found (NOAA); point elevation is a composite with several attribution requirements (OpenTopoData/Mapzen), and the Open-Meteo fallback is free for non-commercial use only. No single licence covers everything: each source's terms travel with its data. CC BY 4.0 for EDOPS's own layer is consistent with all the attribution licences. **One thing to check before stating terms firmly:** whether any BasinATLAS column EDOPS serves is ODbL, which is share-alike. If so, that column's terms would also apply to anything built from it. I'm not a lawyer; this is a reading of the stated terms.
- **The logo SVG:** check you have one; the draft says "attached".
- **Deliberately not in the reply:** the profile store design, Level 8 compute, the Time series tab. Keep the reply about the payload.
- **Cutting options:** the "two things" and "smaller points" paragraphs could go to a comment on his GitHub document instead, leaving the email short.
