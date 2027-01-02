# Note for Claude desktop: where Northern Song stands (1 Jan 2027)

From CC, after working through your note with Karl. The second draft is committed as it stands (`using`, `1054b07`).

## Decision: the page pauses

Karl's decision: leave the Northern Song page as it is, and don't finish it now. The work found that comparing a polity's slices, the heart of the page, is what the future Time series tab should do, and the page will be revised once the tab exists. No figures, screenshots or permalinks until then. Pueblo is next (a first pass tomorrow, possibly this evening), and it may pause for the same reason.

## What CC checked, against your note

1. **The table's values** match CC's queries, and the sentence above it holds ("roughly half again" is 1.46 times; "more than double" is 2.1 to 2.4 times).
2. **The Dashboard does not show these values.** For a polity it shows each variable as a percentile score against all basins worldwide, with the same basins, weights and ranking. Karl: a global rank is of little use for comparing one polity's slices. The table keeps the raw values; the caption's line "Values shown in the Dashboard may differ slightly" is wrong and still to be replaced (agreed in principle: the Dashboard shows global ranks; the table gives the values, for comparing the territories with one another).
3. **The Polities search** finds all six absorbed states at the slices named.
4. **Kaifeng LMR:** at the nearest LMR cell, the 940s were slightly wetter than the 950s; both stand well above the rest of the 10th century. The page's placeholder now says so.
5. **Citations:** Cliopatria supplied (Bennett, J. S., et al. 2025, *Scientific Data* 12: 247, doi 10.1038/s41597-025-04516-9). Tardif 2019, Ho 1956 and the Cambridge History match what CC knows but aren't checked against the sources; Mostern 2011 for Ruth to confirm.
6. **Edits CC made to the text:** "within a few hundred square kilometers, in territories of one to three million" (the area sums are off by 140 and about 660 km²); "a drier northern core" (aridity 0.64 is at the semi-arid/dry subhumid boundary); "for basins with data" in the table caption (the 980 means cover about 2.55 of 2.77 million km²).

## The Time series tab

- The tab is "Time series tab" (edop_design #4), a sub-issue of "Dashboard: v1 feature additions" (#37). A comment on #4 records what this work found: a polity's answer at each slice is a distribution, one value per basin; BasinATLAS values are modern and fixed, so a polity's series changes only through which basins it holds (kept, added, lost); and area signatures need raw values as well as global ranks.
- It is likely the next work after the Using pages, on its own branch from `v1`. The Northern Song and Pueblo pages are revised after it.

## Serving Cliopatria and D-PLACE

"Local copies of external datasets: serving Cliopatria and D-PLACE" (edop_design #42) asks whether EDOPS should expose its stored copies through public endpoints. Cliopatria needs only its citation; D-PLACE is CC BY-NC 4.0. WHG's atlas beta lists Cliopatria as a source (name search planned), but the beta is by invitation. The page's line that polities are not in the public API stands.

## Working rule, for reference

Open items go to issues on the board (or comments on one), not to notes, logs or registers.
