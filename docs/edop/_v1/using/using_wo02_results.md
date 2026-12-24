# using_wo02 results: the Demonstrators page

23 Dec 2026, branch `using`. Spec `using_wo02.md`. Handles a home for the applets (`edop_design` #24).

Built as the spec says (Karl): a Demonstrators page with tiles, each applet at its own address; not one page with two tabs.

## 1. Header
- "Demonstrators" pill between Using EDOPS and Data Explorer, on every new-site page (`app/templates/_edops_header.html`).
- **Fix found on the way:** `site.css` pins the pills at `left: 500px`; only the Using page escaped it, because it loads `profiles.css`, which unpins them. With five pills they ran into the right-hand links on the other pages. The new site's header now adds `edops-pills-flow`, and `site.css` puts those pills in the header's flow. The Sandbox and Workbench headers keep the pinned position.

## 2. The Demonstrators page (`/demonstrators`)
- `app/templates/demonstrators.html`: placeholder intro (`#demo-intro`) and two tiles in the splash's style, wider (at least 24rem) to leave room for a set-up: Societies, African Regions, each linking to its applet.
- `app/templates/_guide_demonstrators.html`: every page needs a help-modal partial named for it; a copy of the Using one.

## 3. The applets
- `/demonstrators/societies` and `/demonstrators/africa` (`app/web/pages.py`) render `workbench.html` with `demo="soc"` or `"afr"`: the new site's header with the Demonstrators pill active, the tab bar hidden, the tab selected. The page title is the applet's name.
- Wrapped, not moved: the Workbench's old embed mode (for the Using iframes, no callers since WO-01) became this mode. The applets are unchanged.
- **Breadcrumb** (Karl, after seeing them): *Demonstrators › name* under the header, linking back; not sticky, so it doesn't sit over the maps. It pushes Societies down by about a line; Karl: fine.

## 4. Links from the example pages
- `app/content/using/societies.md`: "Explore the tool used here →" to `/demonstrators/societies`.
- `app/content/using/africa.md`: the same to `/demonstrators/africa`, and "The Societies tool, for the Sahel →" to `/demonstrators/societies`. Placeholders.

## 5. `/workbench`
- Nothing had to move: the applets and `/workbench` share one template, so retiring `/workbench` does not affect them.
- `/workbench` also holds WH Cities and Ecoregions, which are not under Demonstrators. It is a 0.4 page: blocked in alpha mode (and locally, where `.env` sets it), served on the live 0.4 site.
- Settled (Karl): `/workbench` fades away; nothing in the new site calls it, so it is neither retired nor redirected.

## Tests
- New `tests/using/test_demonstrators.py`: the pill's place on four pages; the page's intro and tiles; each applet under the pill, tab bar hidden, right tab, breadcrumb; the example pages' links. A browser test in `test_using_ui.py`: each tile opens its applet with its panel showing.
- `pytest -m using`: 28 passed in about 17 s.
- Adjusted: the alpha click-through (five pills; Demonstrators pages are new-site pages) and the live alpha page list. With the site-mode, dashboard-page, favicon and version-label files: 44 passed.
- Karl checked the pages, the applets and the header in the browser.

## Needs attention
- The live alpha test lists the Demonstrators pages; it passes only after a deploy.
