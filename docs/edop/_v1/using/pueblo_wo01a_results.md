# pueblo_wo01a results

Spec: `pueblo_wo01a.md`. Notebook: `notebooks/edop/using/pueblo_wo01a.ipynb` (Cells 1–8), run against the v1 alpha (`https://edopsv1a.computingplace.org`). It writes `pueblo_water.png`, `pueblo_lbda.png`, `pueblo_basins.png`, `pueblo_by_place.csv` and `pueblo_by_year.csv` next to itself (not committed).

## 1. Public API only

Only `requests`, `pandas` and `matplotlib`; no database, engine or repo imports. `HOST` is set once in Cell 1. Rivers come from Natural Earth (public domain), as item 3 allows.

## 2. Places

The wo01 list, all 13, written into Cell 2 with group, coordinates, precision note and source. All eight destinations kept.

## 3. Steps

- **One signature (Cell 3):** Cliff Palace, Level 8, bands ABCDET, 1200–1299. Values match wo01 (precipitation 390 / 390, discharge 1.689, aridity 35; LBDA 4 cells, 1200s mean −0.087).
- **All places, both levels (Cell 4):** 26 calls with `flat=true`. Every basin, upstream area, precipitation, discharge and aridity value matches wo01 exactly, and the same places share basins.
- **Water compared (Cell 5):** discharge (log scale) and local / upstream precipitation, per place, both levels.
- **LBDA chart (Cell 6):** Cliff Palace and Santa Clara, 1200–1299, both levels. The two lines move almost together; the Great Drought shows as a run of dry years rather than a deeper one.
- **Map (Cell 7):** the basin outlines the API returned, with Natural Earth rivers.

## 4. Both levels

Every chart, map and table shows Levels 6 and 8. At Level 6 the Mesa Verde basin has the highest discharge of all (81.5 m³/s, the San Juan); at Level 8 Taos, Tesuque and Pecos have little or none.

## 5. Tables

- `pueblo_by_place.csv`: 13 rows, 28 columns (the place, then each Cell 4 value per level, e.g. `precip_yr_l6`, `precip_yr_l8`).
- `pueblo_by_year.csv`: 2,600 rows (13 places × 2 levels × 100 years): LBDA PMDI with p10 and p90, and LMR PDSI. No missing values.

## 6. Report

### What the API couldn't supply

- **The HydroBASINS id.** `id` is the row number in EDOPS's own table (e.g. 154681 for Cliff Palace at Level 8, HydroBASINS 7080612800). Filed: "Signature: return the HydroBASINS id on scope=basin" (edops #9).
- **Mean basin elevation.** wo01 used BasinATLAS's mean; the API gives only the elevation at the point and the basin's minimum and maximum.
- **River lines.** EDOPS holds HydroRIVERS but doesn't serve it; Natural Earth is coarser and misses small streams such as Tesuque's.

### Awkward in use

- The outline (`geom_geojson`) is a JSON string inside the JSON, not an object: it needs a second parse.
- Band variables carry no units in the response; they are only in the catalog.
- Band T lists `geda_scpdsi` outside GEDA's footprint, while `sources` says GEDA was not applied.
- A century of LBDA for 13 places at two levels is 26 Band T calls, one per place and level: the route has no way to ask for several places at once.

### Differences from wo01

Water values (Cell 4): none.

LBDA, drop from the 1200s mean to the Great Drought (1276–1299):

| Place | L6 wo01 | L6 API | L8 wo01 | L8 API |
|---|---|---|---|---|
| Cliff Palace | −1.09 | −1.08 | −1.01 | −1.02 |
| Sand Canyon | −1.09 | −1.08 | −1.03 | −1.08 |
| Pueblo Bonito | −1.22 | −1.25 | −1.18 | −1.21 |
| Aztec | −0.92 | −0.83 | −1.04 | −1.07 |
| Taos | −0.81 | −0.81 | −0.80 | −0.85 |
| Ohkay Owingeh | −0.81 | −0.81 | −0.85 | −0.90 |
| Santa Clara | −1.03 | −1.03 | −0.96 | −1.01 |
| Tesuque | −1.03 | −1.03 | −0.94 | −0.88 |
| Pecos | −0.91 | −0.92 | −0.88 | −0.86 |
| Walpi | −1.27 | −1.27 | −1.27 | −1.37 |

Most differ by 0.05 or less; the largest are Aztec at Level 6 (0.09) and Walpi at Level 8 (0.10). The cause is method, confirmed in the engine (`_band_t_lbda`, `scripts/edop/areas/engine.py`): it weights each cell by the share of the cell inside the basin and leaves out cells that only touch it; wo01 averaged every touching cell equally. Basins with few cells move most. The ordering of places doesn't change.

### Pecos's zero discharge at Level 8

The zero is in BasinATLAS, not introduced by EDOPS. The record for basin 7080650110 (EDOPS's copy is a verbatim extraction) has annual discharge 0.0 m³/s but a monthly maximum of 0.794 m³/s, which an annual mean of zero cannot have; runoff is 17 mm/yr; the two basins upstream carry 0.023 and 0.016 m³/s and the one downstream 0.098 m³/s. The record is not consistent with itself; treat Pecos's Level 8 discharge as unreliable. Not compared with a gauge record.

## Also during this work order

- "Signature: return LBDA on scope=basin" (edops #8) was filed and then closed: the basin scope has returned LBDA since whgmodal WO-02 (`778255b`). CLAUDE.md's "open" note for it is stale, to correct at the next update.
- The notebook was first edited by rewriting the file directly; from Cell 5 on, with the notebook editing tool, as the notebook rules require.

## Needs attention

- edops #9 (HydroBASINS id).
- Whether to serve river lines, mean elevation and units (not filed).
- CLAUDE.md: the LBDA `scope=basin` line.
- The placeholder text between cells (Karl).
