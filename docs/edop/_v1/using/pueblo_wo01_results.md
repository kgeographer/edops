# pueblo_wo01 results

Spec: `pueblo_wo01.md`. Notebook: `notebooks/edop/using/pueblo_wo01.ipynb` (Cells 1–6). Places: `notebooks/edop/using/pueblo_places.csv`. Outputs (gitignored): `output/edop/using/pueblo_wo01_{table,cells,cells_l8}.csv`, `pueblo_wo01_maps.png`.

**Period.** Precipitation and aridity are WorldClim, about 1970–2000 CE. Discharge is a modern long-term average; the EDOPS docs don't state its years (to confirm in the HydroATLAS documentation). None of these values describes the 13th century. LBDA and LMR do: they are reconstructions by year.

## 1. Places

13 places, each with a cited source and a precision note.

- **Origin:** Cliff Palace (Mesa Verde); Sand Canyon Pueblo, **approximate**: the only published point (Colorado Birding Trail) is probably the trailhead; the NRHP listing restricts the location.
- **Earlier episode:** Pueblo Bonito (Chaco); Aztec Ruins (GNIS).
- **Destination:** Taos, Ohkay Owingeh (GNIS point of the two on its page), Santa Clara, San Ildefonso, Tesuque, Cochiti, Tyuonyi (GNIS 2038734; Wikipedia gives only Bandelier's point), Pecos (the park's main unit, which contains the pueblo).
- **Stayed:** Walpi (Hopi).
- **Dropped:** Yellow Jacket Pueblo. No source gives a point (Crow Canyon: "14 miles northwest of Cortez"; Wikidata Q21010509 has none; register location restricted). The town of Yellow Jacket is a different place.

All 26 place–level pairs fall in a basin.

## 2. Table

Local / upstream precipitation (mm/yr), water provenance class (the profile route's rule, thresholds unchanged), discharge at the basin outlet (m³/s).

**Level 6**

| Group | Places | Basin | Pre s / u | Water | Discharge |
|---|---|---|---|---|---|
| origin | Cliff Palace, Sand Canyon | 7060607440 | 311 / 365 | Local-dominant | 81.5 |
| earlier | Pueblo Bonito | 7060618200 | 246 / 246 | Catchment-uniform | 2.2 |
| earlier | Aztec Ruins | 7060619360 | 616 / 615 | Catchment-uniform | 14.2 |
| destination | Taos, Ohkay Owingeh | 7060636480 | 451 / 456 | Local-dominant | 48.6 |
| destination | Santa Clara, San Ildefonso, Tesuque, Cochiti, Tyuonyi | 7060674070 | 360 / 430 | Local-dominant | 69.0 |
| destination | Pecos | 7060690100 | 376 / 377 | Catchment-uniform | 6.9 |
| stayed | Walpi | 7060653540 | 253 / 253 | Catchment-uniform | 3.7 |

**Level 8**

| Group | Place | Basin | Pre s / u | Water | Discharge |
|---|---|---|---|---|---|
| origin | Cliff Palace | 7080612800 | 390 / 390 | Catchment-uniform | 1.7 |
| origin | Sand Canyon | 7080607080 | 350 / 350 | Catchment-uniform | 3.9 |
| earlier | Pueblo Bonito | 7080635120 | 253 / 253 | Catchment-uniform | 0.5 |
| earlier | Aztec Ruins | 7080619360 | 316 / 615 | **Exogenous water supply** | 14.2 |
| destination | Taos | 7080628910 | 506 / 506 | Catchment-uniform | 0.8 |
| destination | Ohkay Owingeh | 7080636480 | 446 / 456 | Local-dominant | 48.6 |
| destination | Santa Clara | 7080639420 | 407 / 460 | Local-dominant | 59.6 |
| destination | San Ildefonso | 7080640910 | 411 / 459 | Local-dominant | 60.2 |
| destination | Tesuque | 7080639500 | 440 / 440 | Catchment-uniform | 0.2 |
| destination | Cochiti, Tyuonyi | 7080646430 | 398 / 458 | Local-dominant | 61.1 |
| destination | Pecos | 7080650110 | 504 / 587 | Local-dominant | **0.0** |
| stayed | Walpi | 7080641850 | 261 / 284 | Local-dominant | 0.9 |

Aridity and elevation are in the notebook and `pueblo_wo01_table.csv`.

- Level 6 basins are large: the two origin sites share one, and five destinations share another. Level 8 separates every place except Cochiti and Tyuonyi.
- Aztec (on the Animas) is the only exogenous case, and only at Level 8 (upstream precipitation 1.95 × local).
- Tesuque's Level 8 basin is small (514 km²) with 0.2 m³/s, as the spec expected for a small tributary.

## 3. Map

`pueblo_wo01_maps.png`: Level 6 and Level 8 side by side on one frame, basins outlined by group, places labelled, HydroRIVERS Strahler order 4 and up.

## 4. LMR and LBDA cells

Drop from the 1200s mean to the Great Drought (1276–1299). LBDA: June–August PMDI, cells whose 0.5° box overlaps the basin. LMR: annual PDSI, the 2° point inside the basin, else the nearest.

**Level 6**

| Group | Basin (places) | LBDA cells | LBDA drop | LMR point | LMR drop |
|---|---|---|---|---|---|
| origin | Cliff Palace, Sand Canyon | 14 | −1.09 | nearest | −0.06 |
| earlier | Pueblo Bonito | 11 | −1.22 | inside | −0.03 |
| earlier | Aztec | 6 | −0.92 | nearest | −0.04 |
| destination | Taos, Ohkay Owingeh | 12 | −0.81 | nearest | −0.08 |
| destination | Santa Clara … Tyuonyi | 15 | −1.03 | inside | −0.08 |
| destination | Pecos | 18 | −0.91 | inside | −0.07 |
| stayed | Walpi | 7 | −1.27 | inside | −0.01 |

**Level 8, LBDA only** (LMR's 2° cell is larger than every Level 8 basin here)

| Group | Place | Cells | Drop |
|---|---|---|---|
| origin | Cliff Palace | 4 | −1.01 |
| origin | Sand Canyon | 4 | −1.03 |
| earlier | Aztec | 3 | −1.04 |
| earlier | Pueblo Bonito | 5 | −1.18 |
| destination | Taos | 4 | −0.80 |
| destination | Ohkay Owingeh | 6 | −0.85 |
| destination | Pecos | 2 | −0.88 |
| destination | Tesuque | 2 | −0.94 |
| destination | Santa Clara | 3 | −0.96 |
| destination | Cochiti, Tyuonyi | 2 | −1.01 |
| destination | San Ildefonso | 1 | −1.04 |
| stayed | Walpi | 2 | −1.27 |

1250–1300 means and the 1200s means are in the notebook and the CSVs.

- LBDA shows the drought in every basin at both levels. LMR barely registers it (−0.01 to −0.08).
- LMR's grid is too coarse here: one point per Level 6 basin, three of seven by nearest point, and two destination basins carry identical values. Origin and destination basins share no LMR point.
- LBDA PMDI is not standardized; values are not strictly comparable across places. No uncertainty is attached to these means, and Level 8 rests on 1 to 6 cells per basin.

## Needs attention

- Pecos at Level 8: discharge exactly 0 for a 902 km² basin; check against the source.
- The discharge period: confirm the years in the HydroATLAS documentation.
- Sand Canyon's point is probably a trailhead; replace it if a better published point turns up.
