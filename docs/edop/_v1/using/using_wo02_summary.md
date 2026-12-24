# using_wo02 summary: the Demonstrators page

23 Dec 2026, branch `using`. Handles a home for the applets (`edop_design` #24). Detail in `using_wo02_results.md`.

## Done
- **Header:** a Demonstrators pill on every new-site page; the pills now sit in the header's flow on every page (they overlapped the right-hand links everywhere but Using).
- **Demonstrators page:** `/demonstrators`, a placeholder intro and two large tiles, Societies and African Regions.
- **Applets:** `/demonstrators/societies` and `/demonstrators/africa`, full pages under the new header, one tab each, unchanged; a breadcrumb back to Demonstrators.
- **Links:** the Societies and African Regions example pages link to their applets; African Regions also to Societies.
- **`/workbench`:** fades away; nothing in the new site calls it (Karl).
- **Tests:** `pytest -m using`, 28 passed.

## Gate
Karl checked the pages, the applets, the breadcrumb and the header in the browser. All front end.

## Needs attention
- The live alpha test lists the new pages; it passes only after a deploy.
