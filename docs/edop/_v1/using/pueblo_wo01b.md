# pueblo_wo01b: notebook fixes, units and basin id

**Goal.** Make the notebook ready to publish, and close two API gaps it found.

**Issues.** `edops` #9 (HydroBASINS id); `edop_design` #23 (Pueblo panel), #38 (companion notebooks).

## 1. API: two additions on `scope=basin`
- The HydroBASINS id (edops #9).
- Units for each variable, from the catalog, in both the normal and `flat=true` responses.
- Additions only. No existing field changes name, type or place: WHG calls this route.
- Update the schema example, API guide and tests.

## 2. Notebook
- Pecos at Level 8: replace "0 (none)" with "source value unreliable".
- Sand Canyon: label it "trailhead (approximate)" and drop the remark about its location being restricted.
- Replace Wikipedia as the coordinate source with the Park Service or USGS where they give a point; report any that move a place to another basin.
- By-place table: one row per place and level, with units.
- Drought chart: extend to 1100–1350, marking 1130–1180 and 1276–1299, and add Pueblo Bonito.

## Provisos
- Units and id reach the notebook only once the alpha is updated. Karl reviews that deploy.
- River lines, mean elevation and the outline format stay as they are.

## Acceptance
WHG's current calls return the same values as before, and Karl runs the notebook top to bottom against the alpha.

Deliverables: the updated notebook, `pueblo_wo01b_results.md` and `pueblo_wo01b_summary.md` in `docs/edop/_v1/using/`.
