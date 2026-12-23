# using_wo01 results: the Using EDOPS splash

22–23 Dec 2026, branch `using`. Spec `using_wo01.md`. Handles the Overview panel (`edop_design` #19). Commits `8262fcf` (spec revised), `1881378` (build), `d4b8af8` (page text moved).

## Spec changes (Karl, before the build)
- Item 3, the Demonstrators stub, removed: it is its own issue (a home for the applets, `edop_design` #24), not called by anything until the Societies and African Regions pages link to it.
- The WO's work issue in `edops` (#7) closed as a duplicate: a work order is a document handling issues, not an issue of its own.
- Tiles: name, two placeholder sentences, then the placeholder image (Karl).
- WHG page: two tabs, Narrative and Examples; Examples keeps the sample profiles built in whgm WO-08.

## 1. The splash (`/using`)
- `app/templates/using.html`: the left column, tabs, iframes and their script removed. The intro in `#using-intro`, current text kept as placeholder. A grid of five tiles (`.use-card`, `auto-fill` columns of at least 15rem, so it wraps): Societies, African Regions, Pueblo Migration, WHG, Northern Song, each a link to `/using/<slug>`.
- Old links: `/using?tab=<slug>` answers 307 to `/using/<slug>`; `tab=whg` with `place` or `view` goes to the Examples tab with them; `tab=overview` stays on the splash.

## 2. The example pages (`/using/<slug>`)
- One route (`app/web/pages.py`, `USING_PAGES`), one template (`app/templates/using_page.html`), text from `app/content/using/<slug>.md` rendered with `markdown`; an unknown slug is 404.
- Breadcrumb *Using EDOPS › name* (sticky; the first part links to `/using`), *← All examples* at the foot; the Using EDOPS pill stays active.
- Each page: heading, five placeholder paragraphs, two placeholder images (dashed boxes, `.use-img`). Placeholders marked with `ph-inline`.
- WHG: Narrative and Examples tabs; `?tab=examples` opens Examples and the tab is kept in the address. `/profiles` now answers 307 to `/using/whg?tab=examples` with `place` and `view`.
- Page text first went in `app/data/using/`, which is gitignored (needed a force-add); moved to `app/content/using/`, which is not. Real images, when they come, go in `app/static/using/`.

## Tests
- New `tests/using/` with its own marker (`pytest -m using`): `test_using_pages.py` (splash, five pages, WHG tabs, redirects) and `test_using_ui.py` (tiles out and back, the breadcrumb in view after scrolling, the WHG examples and level switch). 19 passed in about 15 s.
- Removed `tests/dashboard/test_using_ui.py` (the old tabs); its WHG level-switch test moved to the new file.
- Adjusted: the alpha click-through crawl (Using pages are new-site pages; the embedded applets are gone) and the live alpha page list. Those files and `test_dashboard_page.py`, `test_favicon.py`: 17 passed.
- Karl checked the splash and pages in the browser.

## Needs attention
- **The Societies and African Regions applets have no address under Using.** `/using/societies` and `/using/africa` are now example pages; the applets return with the Demonstrators work (#24). Locally they are still at `/workbench`, which the alpha blocks.
- `tests/test_live_alpha.py` lists the five pages; it fails against the alpha until `using` is deployed.
- `main` and `dashboard` still track `docs/design/`: checking out `using` (16 Dec) and merging removed files from the `edop_design` clone (restored). Merge `v1` into a branch before checking it out.
