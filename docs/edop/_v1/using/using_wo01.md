# using_wo01: the Using EDOPS splash (#19)

**Goal.** Replace the left-column layout of `/using` with an intro and a grid of example tiles. Each tile opens a placeholder page. Content comes later; this is about seeing the structure.

**Handles.** Overview panel (`edop_design` #19).

## 1. The splash (`/using`)
- Remove the left column, the tabs and the iframes.
- Keep the intro. Give its div the id `using-intro`, and keep the current text, marked as placeholder.
- Below the intro, add a grid of five tiles that wraps as the width narrows. Each tile has a placeholder image, a name and a sentence or two of placeholder text, and the whole tile is a link.
- The tiles, in order:
  1. Societies → `/using/societies`
  2. African Regions → `/using/africa`
  3. Pueblo Migration → `/using/pueblo`
  4. WHG → `/using/whg`
  5. Northern Song → `/using/northern-song`
- Old `?tab=` links land on the matching page, or on `/using`.

## 2. Placeholder pages (`/using/<slug>`)
- Each page is a markdown file rendered by the app inside the shared header, with one template for all five. The app already has the `Markdown` library. Images sit beside the markdown or under static; CC chooses.
- At the top is a breadcrumb, *Using EDOPS › [name]*, whose first part links to `/using`. It stays in view while the page scrolls. At the foot is *← All examples*. The "Using EDOPS" pill stays active.
- Each page has a heading, a placeholder image and a few lines of placeholder text, enough to make it scroll.

## Provisos
- Mark placeholders visibly, using the existing `ph-inline` style. The repo is public.
- Don't write content: placeholders only.
- Keep layout and CSS modest; it gets adjusted once seen.

## Acceptance
Karl opens `/using`, opens each tile, scrolls a page with the breadcrumb in view, and returns by the breadcrumb and by the foot link. All at desktop and narrow widths.

Deliverables: `using_wo01_results.md` and `using_wo01_summary.md` in `docs/edop/_v1/using/`.
