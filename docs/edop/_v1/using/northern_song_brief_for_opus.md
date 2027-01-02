# Brief: the Northern Song page

For a writing session in Opus desktop, with Karl. A first draft of `app/content/using/northern-song.md` exists (Claude desktop, 1 Jan 2027). **This revision (1 Jan 2027) asks for a second draft** built around a step-through of the expansion, state by state, using the territories Cliopatria holds for the states the Song absorbed; see "Revision: the step-through" below. Attach the current draft as well. Attach `app/content/using/societies.md` (the model page) and `app/content/using/africa.md` (the most recent page) with this brief.

## The page

Each Using page is a short account of one study: the question, background and goals, the steps taken, then what it suggests, and sources. Northern Song is a **Worked example** (a band on its tile, a pill beside its title), not a demonstrator: there is no applet to try. Its closing section invites the reader to do something similar, in the Dashboard (Polities) or through the API, rather than "Try it".

The splash tile reads: "The environmental character of the territory the Northern Song gained between 962 and 980 CE."

Figures are written as a line of their own: `{figure NN: label}` for one image, `{figures NNa=Caption NNb=Caption: label}` for a row of small images, `{figure NN right: label}` for a small image floated beside the paragraph that follows it. Until an image exists the line shows as a placeholder box, so the draft can place figures freely; Karl takes the screenshots to match.

## House style

- Plain Markdown. No first person in the narrative. American spelling.
- Plain, direct wording for an academic reader; no promotional tone. This is not an academic paper: cite sources, but no scholarly apparatus.
- Measurement kept apart from judgment: say what was observed, then what it might mean, and mark the second as interpretation.
- Correspondence, never causation: seeing the expansion move into wetter land does not explain it.
- Links off the site open in a new tab automatically; write ordinary Markdown links.

## What the record says

From the February method note (`docs/edop/early/northern_song_overlay_method.md`), the Using strategy doc (`docs/design/using/UsingEDOPS_strategy.md` §5.4, written from Karl's account), the Demo and Surface records, and CC's checks of the database on 31 Dec 2026.

**How it came about.**
- February 2026, early in the work that joined Cliopatria's polity boundaries to EDOPS. Working in a notebook with Claude Code, Karl asked to see the Northern Song: a case Ruth Mostern knows well as a historian of the period and region. The aim was to map a transition: the territory expanding south over a short span, into land much wetter than at the start.
- Three maps of the territory at 962, 970 and 980 CE, with aridity painted on each basin inside it, were kept at one extent and zoom and used as a slide transition: the territory grows across a fixed frame.
- Shown to Ruth, it was the "hero shot" that convinced her of EDOPS's potential value, because it put an environmental dimension on a process she knows in detail.
- At the same time, an LMR (Last Millennium Reanalysis) enrichment for Kaifeng, the Northern Song capital, was made for Ruth; it found the 950s the wettest decade, just before the Song consolidated (`docs/edop/early/experiments_log.md`). Check before using.

**How it carried forward.** The Northern Song became a polity example in the Sandbox (Demo phase), where the polity–basin crosswalk was built, and is one now in the Dashboard and on the splash page's polity list. It is also the project's benchmark for slow temporal queries: HYDE land use for Northern Song over 1,000 years went from 63 s to 7 s when the query was reshaped (Dashboard WO-07). Background only; probably not for the page.

**The territories (Cliopatria, checked 31 Dec 2026).** Cliopatria holds six rows for the Northern Song (961; 962–969; 970–979; 980–989; 990–1017; 1018–1027), but only three distinct phases: 961 and 962–969 differ by a fraction of a square kilometer, as do 980–989 and later. Hence the three dates.

| Date | Territory (km²) | Level 8 basins in it |
|---|---|---|
| 962 | about 902,000 | 1,212 |
| 970 | about 1,579,000 | 2,030 |
| 980 | about 2,766,000 | 2,848 |

Basin counts are from the crosswalk the app uses (`temporal.polity_basin08_crosswalk`), counting basins that touch the territory. The February note's counts (about 1,400, 2,600, 4,200) predate the crosswalk and are not to be used.

**What the maps show.** The early territory, in the north, is mostly dry; the expansion takes in the humid south. By 980 the state's environment is a different thing from what it was in 962. Basins are colored individually, so the variety inside the territory is visible, not averaged away.

**A beat planned, not yet made: what was the climate doing?** EDOPS holds LMR, which reaches the 960s and 970s; in the Dashboard this is the polity's Band T for, say, 960–980.
- The aridity maps and LMR measure different things. The aridity index is absolute and modern: how wet each basin is, from present-day climate; its point is the contrast between places. LMR gives departures from its own long-term mean: whether those years were wetter, drier, warmer or cooler than usual in each grid cell. It says nothing about whether the south was wetter than the north.
- So LMR cannot contradict the triptych; it answers a different question: was the climate unusual while the expansion happened? If the north was in drought, that adds to the story, with caution. If nothing stands out, that is a result too: the expansion moved into wetter country in ordinary times.
- LMR's cells are about 2° (some 200 km): coarse, but the territory spans many of them.
- GEDA, the Eurasian drought atlas, begins in 1000 CE and does not reach this span.
- Karl will make the Band T screenshot; the draft should not state what it shows. Leave an inline question.

**Do not repeat.** The original triptych (September summary, `EDOP_summary_20260909.pdf`, Figure 1) is captioned "an 18-year period in the 11th century". The dates are 962 to 980: 18 years in the 10th century.

## Revision: the step-through

The first draft shows the Song's territory at three dates. Cliopatria also holds the territory of each state the Song absorbed, so the page can show what was added at each step, and readers can repeat every step in the Dashboard. The triptych moves to the end, as the hero shot.

**Cliopatria confirms the grouping, to the decade (CC, 1 Jan 2027).** Cliopatria records these states in ten-year rows. Jingnan and Later Shu end with the 962–969 row; Southern Han, Southern Tang, Wuyue and Northern Han end with 970–979. Song's area grows by exactly theirs: 902,189 km² at 962; plus Jingnan and Later Shu gives 1,579,380 against Cliopatria's 1,579,520 at 970; plus the four later states gives 2,765,295 against 2,765,956 at 980. Cliopatria cannot confirm the exact years (963, 965, 971, 975, 978, 979), and it has no separate Hunan in the 960s (Southern Chu ends in 959). Those stay with the history references. The draft may say: "Cliopatria records these conquests by decade: the 970 territory adds Jingnan and Later Shu, and the 980 territory adds the four states taken in the 970s."

**The absorbed states, and what they added (CC, 1 Jan 2027).** Area-weighted means over each shape's Level 8 basins, from the crosswalk, not from the Dashboard. Aridity index (BasinATLAS, precipitation over potential evapotranspiration; 1.0 means they balance, lower is drier) and annual precipitation:

| Shape | Basins | Aridity index | Precipitation (mm/yr) |
|---|---|---|---|
| Northern Song, 962 | 1,212 | 0.64 | 691 |
| Jingnan (absorbed in the 960s) | 131 | 0.97 | 1,018 |
| Later Shu (absorbed in the 960s) | 945 | 1.02 | 1,009 |
| Northern Song, 970 | 2,030 | 0.80 | 829 |
| Southern Tang (absorbed in the 970s) | 1,080 | 1.31 | 1,499 |
| Southern Han (absorbed in the 970s) | 388 | 1.33 | 1,665 |
| Wuyue (absorbed in the 970s) | 208 | 1.37 | 1,452 |
| Northern Han (absorbed in the 970s) | 50 | 0.49 | 468 |
| Northern Song, 980 | 2,848 | 1.02 | 1,119 |

- Each step adds wetter land, and the wettest comes second: the states of the 970s are wetter than those of the 960s.
- Northern Han runs the other way (drier than the Song core) but is small (26,000 km²). A useful counterexample, in one sentence.
- These are the record, not text for the page. The page quotes what the Dashboard shows; Karl takes the screenshots, and the draft should not state values the screenshots have not shown. Leave inline questions.

**The steps (replacing the first draft's Steps).** Each one is a Dashboard action a reader can repeat: the Polities search finds all six states, with slices covering the right years.
1. **Song at 962.** Northern Song, the 962 slice: the territory and its signature. Figure: map and signature.
2. **The first absorption, the 960s.** Later Shu and Jingnan, each at its 962–969 slice. Figure: a row of two.
3. **Song at 970.** The signature moves toward what it took in. Figure: map and signature.
4. **The second absorption, the 970s.** Southern Tang, Southern Han and Wuyue at 970–979, and Northern Han as the exception. Figure: a row of three (Northern Han in the text only, or a small right-floated figure).
5. **Song at 980.** Figure: map and signature.
6. **The climate at the time.** The LMR beat as in the first draft (Band T for 960–980); keep its caution and inline question.
7. **The hero shot.** The triptych of 962, 970 and 980, one extent and zoom, aridity per basin, with the absorbed states outlined and labeled in the 970 and 980 panels. The Dashboard cannot draw the outlines; CC will make this figure with a script from the Cliopatria shapes. Figure: a row of three, or one wide image.

**Replication.** Note in "Doing something similar": the steps run on EDOPS's stored copy of Cliopatria, which is published and citable, so the shapes can be had from Cliopatria directly; what EDOPS adds is the overlay with the basins and the signature. Public endpoints for these stores are an open question (planning issue edop_design #42, "Local copies of external datasets: serving Cliopatria and D-PLACE"); the page should not promise them. WHG's atlas is adding Cliopatria, but its beta is by invitation: leave it out.

## The history: Claude's task

The page needs historical context, filled out by Claude with references Karl can read, written so that Ruth Mostern can correct it later. Starting point, from the strategy doc and unconfirmed: the Song was founded in 960 and in the following two decades absorbed the southern kingdoms (Jingnan and Hunan 963, Later Shu 965, Southern Han 971, Southern Tang 975, Wuyue 978) and Northern Han in the north (979).

- Check the dates and names against references; cite them.
- Keep it short: what the expansion was, and what a historian might ask of it with an environmental dimension added (revenue, agriculture, transport, administration in a wetter south). Mark that second part as interpretation.
- Note in the draft, inline, that the section awaits Ruth's review.
- Cliopatria's shapes match the conquests by decade (see the revision above). The first draft's history paragraph stands as a starting point; the exact years and Hunan 963 still need references.

## Outline (first draft; Steps now replaced by the step-through above)

1. **The question.** As on the tile: the environmental character of the territory the Northern Song gained between 962 and 980.
2. **Background.** The Song and its expansion (Claude's history task); Cliopatria as the source of the territories; how the example came about, briefly.
3. **Steps.**
   1. The territories from Cliopatria at three dates, and the basins inside each.
      - **Figure (row of three):** the territory at 962, 970 and 980, aridity painted per basin, one extent and zoom in all three.
   2. The polity's signature at one date: its environment as numbers.
      - **Figure:** the signature beside the map for one date (the Dashboard, Polities).
   3. The climate at the time, from LMR's Band T for 960–980 (the new beat).
      - **Figure:** Band T for 960–980: LMR temperature, precipitation and drought.
4. **What it suggests, and what it can't.**
   - What it makes visible: a polity's environmental footing can change quickly as it expands, and that can be seen and measured from its boundaries and a set of environmental variables.
   - Limits: the aridity values are modern (BasinATLAS), so the maps show where the state reached, measured by today's climate; LMR adds conditions at the time, coarsely. The boundaries are Cliopatria's approximations of a state's extent at a date. Seeing the expansion move into wetter land does not explain the expansion, nor say the environment mattered to it.
5. **Doing something similar.** Any polity Cliopatria covers can be read the same way: the Dashboard's Polities search, a slice date, a painted variable, Band T for a span; or the API. Karl to supply Dashboard permalinks for the three dates.
6. **Sources.** Cliopatria (citation to be supplied); BasinATLAS (Linke et al. 2019, as on the other pages); LMR v2.1 (Tardif et al. 2019); the history references.

## What to hand back

A second full draft of `northern-song.md` in Markdown, with figure lines placed and labeled by what each should show. Mark anything unsettled (the LMR result, permalinks, the history awaiting Ruth) as an inline question.
