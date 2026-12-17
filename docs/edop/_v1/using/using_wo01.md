# using_wo01: Using EDOPS restructure, structure with placeholder content

**Goal.** Rebuild the Using EDOPS page as an intro plus six example tiles, each opening an illustrated narrative page, and give the two interactive tools a home on a new Demonstrators page. All content is placeholder. The point is to see the structure working, so it can be judged before any writing goes in.

**Background.** The current `using.html` mixes worked examples and embedded tools in a left-tab layout. The decision of 7 Dec separates them: narratives on Using EDOPS, tools on Demonstrators. See `docs/edop/_v1/using/using_handoff_12Dec.md`.

## 1. The Using EDOPS page (`/using`)

- Remove the left column, the tab mechanism and the iframe loading.
- Keep the header and the intro. Give the intro div an id (`using-intro`) and keep its current text, marked as placeholder.
- Below the intro, add a grid of six tiles that wraps as the width shrinks. Each tile has a placeholder image, the example's name and a placeholder sentence or two, and the whole tile links to its narrative.
- The tiles, in order:
  1. Societies → `/using/societies`
  2. African Regions → `/using/africa`
  3. The Sahel line → `/using/sahel`
  4. Pueblo → `/using/pueblo`
  5. WHG → `/using/whg`
  6. Northern Song → `/using/northern-song`
- Old `?tab=` links should land somewhere sensible: on the matching narrative, or on `/using`.

## 2. Narrative pages (`/using/<slug>`)

- Each narrative is a markdown file rendered by the app inside the shared EDOPS header, using one template for all six. The app already has the `Markdown` library. Each narrative's images sit in a folder beside it or under static; CC chooses.
- At the top is a breadcrumb, *Using EDOPS › [name]*, with the first part linking to `/using`. The breadcrumb stays fixed in view while the narrative scrolls beneath it. At the foot is a link, *← All examples*. The header's "Using EDOPS" pill stays active on narrative pages.
- Each placeholder narrative has:
  - a placeholder image;
  - a demonstrator link line near the top, where there is one: Societies and African Regions link to their demonstrators, the Sahel line links to both, and Pueblo and Northern Song link to the Dashboard;
  - the five skeleton headings, each with a line of placeholder text: **The question**, **What was brought together**, **What the screens show**, **What it suggests, and what it can't establish**, **Try it**.
- The WHG narrative links to the ten sample profiles. Confirm they stay reachable once the WHG tab is gone.

## 3. Demonstrators page (minimal)

- Add a "Demonstrators" pill to the header. Order: Home, Dashboard, Using EDOPS, Demonstrators, Data Explorer.
- The page has two tiles in the same style as Using EDOPS, for Societies and African Regions, each with a placeholder line.
- The two tools move from `/using/societies` and `/using/africa` to `/demonstrators/societies` and `/demonstrators/africa`, as full pages rather than iframes. Any other link to the old paths is updated.

## Provisos

- Placeholder text and images must be visibly marked, using the existing `ph-inline` style or similar. The repo is public.
- Don't write narrative prose. The placeholders are there to show the structure.
- Layout and CSS stay modest. This is a first look, to be adjusted once seen.

## Out of scope, recorded for later

- What the Demonstrators page says, and whether it works as a top-level item. To be judged once it's live.
- The real intro text, tile texts, narratives and screenshots.
- Previous/next links between narratives.
- Writing list D4 (the Profile tab still says "a few places so far").

## Acceptance

Karl browses `/using`, opens each tile, scrolls a narrative with the breadcrumb staying in view, returns by both the breadcrumb and the foot link, and opens both demonstrators from `/demonstrators`, at desktop and narrow widths.

Deliverables: `using_wo01_results.md` and `using_wo01_summary.md` in `docs/edop/_v1/using/`.
