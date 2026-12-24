# pueblo_wo01: is there a water contrast?

**Goal.** Find out whether EDOPS's water measures separate the places Pueblo people left from the places they went, and give Karl a basis for choosing destination basins.

**Scope (Karl, 24 Dec).** A very limited, general study, not archaeological or anthropological research. The page is to show that environmental signatures can be pulled for points and areas of interest, and that the data for the corresponding basins may help support theories or characterize areas over time.

**Issue.** `edop_design` #23 (Pueblo panel).

## 1. Places
Public, well-known places only; coordinates from published sources, each cited.
- **Origin:** Mesa Verde (Cliff Palace), Yellow Jacket Pueblo, Sand Canyon Pueblo.
- **Earlier episode:** Pueblo Bonito (Chaco), Aztec Ruins.
- **Destination candidates:** Taos, Ohkay Owingeh, Santa Clara, San Ildefonso, Tesuque, Cochiti, Bandelier (Tyuonyi), Pecos.
- **Stayed in place:** Walpi (Hopi).

## 2. Table
For each place at Level 6 and Level 8: basin id, local and upstream precipitation, exogenous water flag, discharge, aridity, elevation. Note places that share a basin.

## 3. Map
The basins and places on the river network, one map per level.

## 4. LMR and LBDA cells
Which LMR and LBDA cells fall under each Level 6 basin. For 1250–1300, and for the Great Drought (1276–1299) against the 1200s mean, report whether either source separates origin from destination.

## Provisos
- A notebook; no app, API or database changes.
- Use existing engine measures and thresholds. Don't tune anything to improve the contrast.
- Aztec is on the Animas, a mountain-fed river, and Tesuque is on a small tributary. Either may go against the expected pattern; report them as found.
- Say what period the precipitation and discharge values describe. They are modern, not 13th-century.
- Report, don't interpret.

## Acceptance
Karl can say from the table and maps whether the contrast holds, at which level, and which destination basins to carry forward.

Deliverables: the notebook, `pueblo_wo01_results.md` and `pueblo_wo01_summary.md` in `docs/edop/_v1/using/`.
