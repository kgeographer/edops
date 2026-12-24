# pueblo_wo01a summary

**Goal.** Redo wo01 as a notebook any EDOPS user could run, through the public API only. Issues: `edop_design` #23 (Pueblo panel), #38 (companion notebooks). Detail: `pueblo_wo01a_results.md`.

**Done.** `notebooks/edop/using/pueblo_wo01a.ipynb`, eight cells, needing only `requests`, `pandas` and `matplotlib` and one `HOST` setting (the v1 alpha): the 13 places; one full signature; all places at Levels 6 and 8; a water chart; an LBDA chart for Cliff Palace and Santa Clara, 1200–1299; a basin map with Natural Earth rivers; two download tables (by place, and by place, level and year). The text between cells is placeholder for Karl.

**Found.**
- The API reproduces wo01's water values exactly.
- Its LBDA numbers differ from wo01's by up to 0.10, because the engine weights cells by their share inside the basin and wo01 did not. The ordering of places holds.
- Missing from the public response: the HydroBASINS id (filed, edops #9), mean basin elevation, river lines and units. The outline arrives as a string to parse twice.
- Pecos's Level 8 discharge of zero is in BasinATLAS itself and contradicts the record's own monthly maximum (0.794 m³/s).

**Initiative taken.** On finding what looked like a gap (no LBDA on the basin scope), CC and Karl filed an issue and started a fix without a work order; CC then found the gap had been closed in December and the issue was closed. The HydroBASINS id issue was filed the same way, from this work.
