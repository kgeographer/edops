# whgm WO-05: CC's assessment of locus queries

16 Dec 2026. Written by Claude Code (Opus) after running WO-05, for the Opus desktop session to read with `whgm_wo05_summary.md` and `whgm_wo05_results.md`. This is an opinion, not a result; the numbers are in the results file.

## Question

Do locus queries from WHG (sets of points, or the hulls WHG makes from them) raise problems that can't be solved, or is a reasonable solution within reach?

## Short answer

Within reach. It is mostly a matter of definition, not of technique. Nearly every awkward result in WO-05 came from treating a locus as an area. Treated as a set of points, each in one basin, a locus yields a small answer: in the usual case one basin, and at a junction two or three.

## Why it is tractable

1. **The hard part goes away once EDOPS stops treating a locus as an area.** The hull's weights describe how the attestations are scattered, not the place (Koblenz: members 4 to 3, hull area 83 to 17). A blended signature hides the junction. A hull with no area (Bangor, one coordinate) is refused by `scope=area` with 422. Each member point, on the other hand, lands in exactly one basin, and the existing 5 km move handles points just offshore.
2. **Grouping by basin gives a small, bounded answer.** The worst case in the fixture is three basins (Khartoum, Level 8). Most loci will give one, so the common case stays as simple as it is now.
3. **The facts for describing a straddle already exist.** The profile store's `neighbours` and `flow` tables say which basin lies across the line and how the two relate (`same`, `up1`, `dn1`). At Koblenz the two basins are siblings, both draining into 2060023010. The profile text does not say this today (it counts neighbours, it names none), but adding it is a rule and template job, not new data. The junction is the interesting fact about Koblenz, so showing it makes the profile better, not just more complete.
4. **The level doesn't change the rule.** Level 8 basins nest inside Level 6 ones, so every Level 6 edge is a Level 8 edge. Going to Level 6 never reunited a locus here, and the same procedure works at both levels. Level 8 simply gives more splits (Khartoum's third basin).
5. **Speed isn't an issue.** Profiles come from the store in about 0.34 s on the server, so two or three per locus is affordable.

## A possible shape, to test

- WHG sends the member points. EDOPS returns the basins they fall in, each with its count of distinct points.
- A primary basin, chosen by most distinct points with a stated tie rule, gets the full profile, including a sentence naming the other basin or basins and how they relate.
- The other basins get a short profile or a link.
- A smaller alternative, which changes the contract less: WHG keeps calling `/api/profile` once per basin it finds and passes the others as a parameter (for example `also=…`), so the text can mention the straddle.

## The real difficulties, none fatal

- **Which points count.** See Karl's note below. One administrative representative point alone gave Khartoum its third Level 8 basin.
- **Counting.** Count distinct points, not members, or duplicates sway the majority (Hamburg: 11 members at 8 points, three OHM relations sharing one). A tie rule is needed even if ties are rare.
- **Point facts.** Setting's elevation and ecoregion depend on the point sent: Koblenz is 173 m from wd:Q3104 and 73 m from pl:108903. Options: one stated point (for example the member nearest the others), or the range across members. The range is more honest and costs little.
- **Contract change.** WHG is a live consumer, so any new parameter or response block should be additive. nginx caches `/api/` by URL, so a list of points in the query string needs a fixed order to cache well.
- **How often it happens.** Six loci chosen to split say nothing about the rate. A modest sample of real WHG loci would show whether splits are rare edge cases or a main path. That matters most for how WHG displays more than one basin.

## Karl's note: administrative areas and names

Point locations for administrative areas are of little use for this purpose. An administrative unit is an area; its representative point is wherever a source happened to put it, and it says nothing about the settlement. Administrative units also come in every size, some of them small, and gazetteer users disagree about whether a municipality and a city are the same thing. Identical names add to it: a search for "New York" can return both the city and the state unless it is restricted to GeoNames feature classes P (populated places) and S (spots, buildings), or their equivalents in the other gazetteers.

The fixture shows this. Its clusters include gn A.ADM1 and A.ADM2 records, OSM `boundary=administrative` relations, and OHM `place=state` and `place=country` nodes. At Hamburg, a city-state, the state's points fall in the city's basin, 5 to 6 km from the city points. At Khartoum, one such point is the only reason for a third basin.

Filtering is WHG's to do, and it fits the line already proposed for the API guide: EDOPS describes the coordinates or area it receives; it does not determine which place they represent. But Stephen should be told plainly: a locus built without restricting members to settlements and spots (P and S, or the equivalent), or offered for a place record that is not one, will give misleading results.

## Overall

"One place, one or more basins, said plainly" is defensible. It is honest about the environment and cheap to build on what exists. Most of the remaining choices are WHG's (which points to send, how to display several basins) or are simple conventions (counting, ties, point facts). What can't be judged from here is how Stephen weighs added contract complexity against making the straddle visible.
