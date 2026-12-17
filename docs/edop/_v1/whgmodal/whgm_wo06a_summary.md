# whgm WO-06a summary: locus profile, follow-up

16 Dec 2026, branch `loci`. Detail in `whgm_wo06a_results.md`.

## Done

- **S8 for a POST:** "Elevation and distances are measured from the most central of the points given." GET and one-point POSTs keep "the point given".
- **Basins that meet at the place:** when the other basin and the profiled one drain into the same next basin (Koblenz, Khartoum), the sentence reads "…whose water joins this basin's in the next basin downstream" (option A). `same_next_basin` is in the `locus` block.
- **`explain`:** the locus sentence is unit `S6.locus` in `units`, `explain.units`, `explain.template` and `explain.notes`.
- **Exemplar:** Koblenz is the 11th pill in the WHG tab of Using EDOPS, in text and template view. The examples page links its stored response, with a `curl` command. "How to read a profile" is rewritten (option C). Karl checked the page in the browser.
- **Tests:** a moved used point other than the medoid; relations computed live when the store has no rows. `tests/test_whg_locus.py` has 30 tests.
- **Templates v27;** v26 kept.
- **Deploy checklist** written (`docs/edop/_deploys/whgm_loci_alpha_deploy.md`). No database step.

## Deployed

- Item 7, 17 Dec: on the alpha at `b36335d`. The POST passes through nginx uncached, WHG's GET calls work at v27, and the POST is in Swagger and the API guide. Smoke tests 40 passed.

## Gate

- Full suite, two runs, one different failure each, both fixed and re-checked on their own:
  - the WHG tab's pill count (11 against 10);
  - the Dashboard's spinner test, a 30 s wait that ran out under the suite's load. It is unrelated to this work, passed three times alone, and its wait is now 60 s like the test's others.
- Otherwise 1139 passed and 61 skipped (live-server tests) in each run. A full run is due at the merge into `v1`.
- Karl chose the item 2 wording and saw Koblenz on the WHG tab. After the deploy he checked the WHG tab and the examples page on the alpha.

## Needs attention

- The Koblenz record is a snapshot: rebuild it when the templates change.
- Koblenz is now also a stored basin for the Dashboard's stored-record mode.
- The POST point limit is Stephen's to give.
