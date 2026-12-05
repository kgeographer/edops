# whgm WO-04: results

Draft, started 5 Dec 2026. So far only the Level 8 section; timings, build figures and the text check are added before the work order closes, **above** the Level 8 section, which is an aside and stays at or near the end. Carry it into `whgm_wo04_summary.md`, also towards the end.

## Level 8: not delivered, and why

**For Opus: to be taken into the draft response to Stephen (WHG), which Opus and Karl write.** WHG will request Level 8. The route delivers the profile of the Level 6 parent basin and says so (`level_requested`, `level_served`, `level_note`). Stephen will want to know why.

**Status.** Level 8 profiles are not built or tested. A test is called for, to be done after WO-04 (Karl, 5 Dec). Sign-off on the template wording is still pending; Karl has decided not to let that hold the work back. The Level 8 template will differ from the Level 6 one.

### CC's assessment (5 Dec)

**Build cost: a rough figure, not an estimate.** Level 8 has 190,675 basins against 16,397 (11.6 times). Scaled straight, the Level 6 build (41 minutes, 101 MB) becomes about 8 hours and 1.2 GB. The time could be off either way:
- `basin06` and `basin08` have no index on `hybas_id`, so lookups by id would get much slower at Level 8 unless one is added.
- Smaller basins mean cheaper geometry work for rivers, ecoregions and borders.
- The one-time ranking for `basin_facts` has to hold all Level 8 basins in memory.
- A 200-basin trial would give a real figure.

**Engineering: modest, not only the build script.** The build calls the generator's own functions, which name `basin06`. A level parameter has to pass through `wo04_fill`, `wo06_rings`, `wo07_classes`, `wo07_rivers`, `wo08_units`, `wo10_profiles`, `ring_now`, `flow_now`, `store_now`, `profile_request`, the build script and `routes_dashboard`. Not verified: that the engine and signature code behave the same at Level 8 inside this build.

**The larger question is whether the text is right.** Rules and wording were developed on Level 6 basins (about 8,000 km² on average; Level 8 about 700):
- Water provenance treats upstream areas under 500 km² as small, which would catch far more basins.
- "More than 1 km of river inside the basin" and "an ecoregion covering 10%" mean something different at that size.
- Neighbour comparisons would describe a much more local area.
- There is no reference to compare Level 8 text against. It has to be read and judged.

Not checked: whether other template wording or thresholds assume Level 6.

**Suggested first step:** a separate, small work order: pass the level through, generate about 30 Level 8 profiles beside their Level 6 parents, and have them read before building all Level 8 basins.
