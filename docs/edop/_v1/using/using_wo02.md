# using_wo02: the Demonstrators page (#24)

**Goal.** Give the Societies and African Regions applets a home: a Demonstrators page reached from the header, each applet at its own address, and links to them from the two example pages.

**Issue.** `edop_design` #24 (a home for the applets).

## 1. Header
- Add a "Demonstrators" pill: Home, Dashboard, Using EDOPS, Demonstrators, Data Explorer.

## 2. The Demonstrators page (`/demonstrators`)
- A placeholder intro, then two tiles in the splash's style (name, two placeholder sentences, then the placeholder image): Societies and African Regions, each linking to its applet.

## 3. The applets
- At `/demonstrators/societies` and `/demonstrators/africa`, as full pages inside the shared header, not iframes. CC finds where they live now (locally under `/workbench`) and moves or wraps them.
- Header only, no breadcrumb: the applets use the whole screen above the fold, Societies especially. A way back is decided once Karl has seen them in place.
- The "Demonstrators" pill stays active on the applet pages.

## 4. Links from the example pages
- Near the top of `/using/societies` and `/using/africa`: a placeholder line, "Explore the tool used here →", linking to the applet.
- On African Regions, a second link to Societies, for the Sahel line.

## 5. `/workbench`
- Whatever the applets still need from it moves with them. Whether `/workbench` itself is then retired or redirected: CC reports; not decided here.

## Provisos
- Mark placeholders visibly (`ph-inline`). Don't write content.
- The applets behave as they do now; this WO moves them, it doesn't change them.

## Acceptance
Karl reaches each applet from the Demonstrators pill and from its example page, and uses it as before, at desktop and narrow widths. `pytest -m using` covers the new pages and links.

Deliverables: `using_wo02_results.md` and `using_wo02_summary.md` in `docs/edop/_v1/using/`.
