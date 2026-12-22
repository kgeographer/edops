# whgm WO-08b: keep the near river when a farther one is named; deploy with WO-08a

Draft of 21 Dec 2026. Follows WO-08a ("Needs attention"). On branch `rivernames`, so WO-08a and this deploy together. Open a work issue in `edops` for this WO, a sub-issue of `edop_design` #9; close `edops` #4 (WO-08a) and this one after the deploy. CC carries out the merge and deploy steps, with Karl reviewing each as it happens; any step needing sudo is Karl's.

## Goal

A profile never loses a true sentence about a nearby river because a farther river can now be named. Then WO-08a and this WO go to the alpha together.

## Items

1. **Both sentences.** Where the rules give a nearby unnamed river (the place "is on a river", or "A river runs about N km from the place") and also a named river farther off within 25 km, the text keeps the nearby sentence first and adds the named river after it, instead of replacing one with the other. Cases from WO-08a: Evesham (the Avon; the River Severn 18 km), Suchiapa (the Grijalva 12 km), Varanasi (a river 2 km; the Ganges 4 km).
   - **Same river:** if the nearby reach belongs to the named river (the distances differ only because one is measured to a HydroRIVERS reach and the other to the OSM line), name it once, with the nearer distance, as now. Say how this is decided.
   - **Wording:** offer two or three forms for the added sentence (for example "The River Severn is about 18 km away."), and how it combines with the "much larger river" sentence (Manaus, Guamo). Karl chooses.
   - No other change to the naming rules, distances or gates.
2. **Templates v29.** The new sentence(s) in `profile_templates.md`, v28 frozen first.
3. **What changes.** Rerun WO-08a's comparison (`whgm_wo08a_river_changes.py`, the same 231 places) against WO-08a's text, and list every S3 change, old and new. The samples should still not change; say if any do.
4. **Register.** Add to `docs/design/deferred_items_register.md`: 107 Natural Earth rivers have no OSM line (95 rivers, 12 lake centrelines); finding them would mean looking for ways tagged with the id, not only relations. For a future developer.
5. **Deploy WO-08a and WO-08b to the alpha.** Write the deploy checklist WO-08a outlined (the river table dumped and restored in one transaction, pull, restart, cache purge) and run it. Push the test commit left unpushed on `v1` from WO-08.

## Provisos

- No store rebuild: river sentences are written on request.
- List anything else under "Needs attention" in one line each.

## Deliverables and gate

- `whgm_wo08b_summary.md`, one page; `whgm_wo08b_results.md` with item 3's list.
- Tests: Evesham keeps "on a river" and names the Severn; Varanasi's same-river check; Khartoum still names the Blue Nile. Full suite before the merge into `v1`.

Gate: Karl chooses item 1's wording and reads item 3's list; on the alpha, requests Khartoum, Evesham and Varanasi, and checks Swagger.
