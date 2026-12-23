# using_wo01 summary: the Using EDOPS splash

22–23 Dec 2026, branch `using`. Handles the Overview panel (`edop_design` #19). Detail in `using_wo01_results.md`.

## Done
- **Splash:** `/using` is an intro and a grid of five tiles (Societies, African Regions, Pueblo Migration, WHG, Northern Song); the left column, tabs and iframes are gone.
- **Example pages:** `/using/<slug>`, one template, text from `app/content/using/<slug>.md`; sticky breadcrumb back to the splash, foot link; placeholders marked. WHG has Narrative and Examples tabs, Examples holding the sample profiles.
- **Old links:** `/using?tab=…` and `/profiles` redirect to the matching page.
- **Tests:** `tests/using/`, run alone with `pytest -m using` (19 passed).

## Not done
- The Demonstrators stub: moved to its own issue (a home for the applets, #24), next.

## Gate
Karl checked the splash and pages in the browser. All front end; no data or API changes.

## Needs attention
- The Societies and African Regions applets have no Using address until the Demonstrators page exists.
- The live alpha test lists the new pages; it passes only after a deploy.
