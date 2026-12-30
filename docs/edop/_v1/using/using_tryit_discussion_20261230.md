# "Try it" and replication on the Using pages: discussion, 2026-12-30

Transcript of an exchange between Karl, Claude (desktop, relayed by Karl) and Claude Code. Turns are verbatim; Claude Code's tool calls and their output are left out.

---

**Karl** (to Claude, opening prompt):

A separate issue that comes to mind as we build this page, the first sections of which are largely authored by me, and the last couple largely by you, is this really an example of using EDOPS? It's an example of my use of EDOPS with the tools to hand. That is, setting up queries to be used in an interface to generate the data that I want. That doesn't mean that somebody can use an API, use the EDOPS API rather, and replicate this work. I think maybe the notion of replication needs to be thought out a little bit more with respect to these using examples. Am I saying, here's a little study that I did, that's true, and you can do the same if you wanted to, using some combination of our graphical interface and our API. Is it really true that somebody could do that? I'm not certain that this matters really. If I'm not making the claim that you could create a page just like this for your own research questions related to cultural variables and environment, using the tools that we've offered, the GUI and the API. I don't think in the case of societies and African regions, we can really state that. I welcome your views on this concern of mine.
**Claude (via Karl):** "Ask CC whether the variables the demonstrator uses are all in the public Level 8 signature: aridity, temperature, seasonality, ruggedness, landform and ecoregion. And would about 1,233 API calls run without hitting the time or rate limits?"

**Karl** (to Claude Code): Any further observations or questions you have on this issue are welcome.

---

**Claude Code:**

For the climate and ecoregion views, mostly yes. For ruggedness and landform, no.

**Variables, compared with the public `/api/signature?scope=basin&level=8`** (I checked a real Level 8 response):

| Demonstrator | In the public signature? | Notes |
|---|---|---|
| Aridity (`ari_log`) | Yes: `aridity`, Band C | The demonstrator plots log(1 + aridity index), so a replicator applies that transform themselves. |
| Temperature (`temperature_annual`) | Yes: `temp_yr`, Band C | |
| Seasonality (`tmp_seas_amp`) | Yes: `tmp_seas_amp`, Band C | Same name. |
| Ecoregion | Partly: `ecoregion` and `eco_id`, Band C | The demonstrator takes the ecoregion polygon containing the society's own point (`dplace.society_spatial`). The signature's ecoregion is the basin's. The two can differ near ecoregion borders; I haven't measured how often. |
| Ruggedness (`relief_range_m`) | **No** | The demonstrator samples elevation in a ±2 km grid around the society's coordinate (`dplace.society_terrain`). The signature has a `relief_range_m` too, but it is the basin's maximum minus minimum: same name, different quantity. |
| Landform (`landform_position`) | **No** | It comes from the same point-window grid. The nearest thing in the signature, `relief_position`, places the point within the basin's elevation range, which is a different measure. |

**About 1,233 calls:**
- **App:** nothing in the app limits request rates; nginx only caches. The Band T time limit applies to polity and areal requests, not to a basin call.
- **Time:** an uncached Level 8 call took about 0.8 s locally, so 1,233 in sequence would take roughly 15–20 minutes. Expect more over the internet; I didn't time the live server.
- **The real constraint is elevation.** Each signature asks OpenTopoData for the point's elevation, and its public service allows about 1 call per second and 1,000 a day. EDOPS saves each answer (`profile.point_elevation`), so a rerun costs nothing, but a first run of 1,233 new points goes past the daily quota. I haven't checked:
  - whether `bands=C` skips that lookup;
  - what a call returns once the quota runs out (probably a missing elevation rather than an error).

  Both are worth checking before the page promises a replication.

**Further observations:**
1. **What's honest to claim:** the climate envelope and the climate half of the environment scan can be replicated from the public API plus D-PLACE's own data. The terrain half and the Isolates environmental rank (it uses the same five variables) can't. The page could say just that.
2. **Not everything comes from EDOPS.** The language families come from Glottolog by way of D-PLACE, and the trait codes and coordinates come from D-PLACE. A replicator gets those from D-PLACE, which is fine; the Try it section should say so.
3. **Societies without a basin:** about 13% of societies have no basin. Calls for them will return 404, or a `point_moved` result if the point is within 5 km of a basin. The counts won't match the demonstrator exactly unless the same rule is applied.
4. **Request count:** the two traits overlap: EA042 has 1,233 societies and EA034 has 775. One pass over the society list (about 1,290 calls) serves both.
5. **A simpler path for the Try it section:** one or two example calls (a pastoralist society's basin, say) plus a sentence on scaling up. That avoids promising a full rerun.

The same question will come up for the other Using pages. Pueblo and Northern Song lean on things the public API may not expose either (Level 6 versus Level 8, polity slices). Checking each page against the API before its Try it section is written would be worthwhile.

---

**Karl:**

I think the phrase try it applies only to societies and African regions. And it means try this demonstrator that we built. In the case of Pueblo and Northern Song, it might be possible to say, try it, and have people do something similar within the interface and or using the API as constructed to try something for their own situation. This is a really tricky aspect of the framing of what using edops is saying or providing. It's an important juncture right now to get this messaging correct. I'm working through it with Claude and with you.

---

**Claude Code:**

I think the distinction you're drawing is the right one. It may help to name the two kinds of page by what the reader can do afterwards:

- **Demonstrators (Societies, African Regions):** finished instruments over a fixed dataset. "Try it" means using what was built: choose a trait or region, watch the views change. Nothing has to be reproducible through the API. The page's job is to say what the instrument shows and what it can't.
- **Case studies (Pueblo, Northern Song, WHG):** accounts of a question taken through EDOPS. The honest invitation isn't "try this" but "do this for your own place or polity". That points to the Dashboard and the API as they exist. It holds only where the steps really can be taken with public tools, so each step on those pages needs checking against what the Dashboard and the API offer. Some steps may have used notebooks or internal routes. Where that's so, the page should say it plainly, or the step should be reframed as what the team did, not what a reader can do.

The messaging risk sits in the second kind. A case study can read as a promise of capability when parts of it were custom analysis. One way to keep that honest is a single closing heading for every page, with different contents. For example, "Doing this yourself" would hold:
- on demonstrators, the link and a sentence on how to read it;
- on case studies, which steps the Dashboard or API covers directly, which need your own analysis, and which aren't public yet.

That last part also says what EDOPS is, without overclaiming: a source of basin signatures and profiles that research can build on, not a finished research tool.

Whether the heading should differ by page type ("Try it" versus "Doing this yourself") or be the same everywhere is a call for you and Claude. If it would help, I can go through the Pueblo and Northern Song steps and mark each one as public Dashboard, public API, or internal or notebook-only, so the question rests on facts.
