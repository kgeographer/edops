# WHG dev page, Bangor: findings (12 Dec 2026)

Page: https://dev.whgazetteer.org/atlas/place/81850/ (Look further → Environment). Read in the built-in browser; full-height capture of the Charts tab taken. Request behind the modal: WHG's `/atlas/place/81850/environment/`, which wraps EDOPS `/api/signature` (Level 8, bands ABCDET, 1770–1870, lat 53.0035, lon -2.91119, basin 53200) and `/api/profile`.

These are observations, not requests from Stephen. None goes into a work order on this note alone.

## Checked and settled

- **HYDE Grazing equals Pasture in every decade.** Not a bug. The EDOPS payload carries `grazing_km2`, `pasture_km2` and `rangeland_km2`, with grazing = pasture + rangeland. Rangeland is 0 for this basin in every epoch, so the two series coincide. WHG charts Grazing and Pasture and leaves out Rangeland, so here two bars repeat each other. That's WHG's display choice.
- **"HYDE 3.4" in the Signature's T-band intro.** Not EDOPS text. The EDOPS payload says HYDE 3.5 throughout; "3.4" comes from WHG's page. Worth a line to Stephen, since the same modal also says 3.5.

## Observed, held for later

- Profile Climate: "of the other five, it is cooler than three" reads awkwardly. No one has raised it.
- Profile Surroundings: "None of them drains into it. It drains into none of them." could be one sentence. No one has raised it.
- Water ("drains directly to the sea") and Coast and reach ("touches the sea") say the same thing.
- Thousands separator used in "19,222 km²" but not in "1087 mm". A nit.
- Level 6 profile and Level 8 signature figures sit side by side and differ (mean temperature 9.0 vs 8.3 °C; precipitation 1087 vs 975 mm; Jan/Jul 3.2/15.3 vs 2.3/14.7 °C). WHG's caveat explains this. Level 8 profiles are planned for the next development period.
- Aridity appears as 1.86 (UNEP index, Level 6 profile) and as 167 (P/PET × 100, Level 8 signature). The same P/PET index, once as a ratio and once × 100, for two different basins (1.86 and 1.67). No action unless a reader asks.

## WHG rendering, for reference

- Charts: monthly precipitation and temperature (basin, WorldClim); LMR PDSI, temperature and precipitation-rate anomalies (2° cell), each with dashed volcanic markers; GEDA on its own chart with its own note; HYDE land use as grouped bars by decade. Each chart has a values table.
- The LMR coverage caveat repeats under each of the three LMR charts.
- The script click on the Environment button left the modal stuck on "Asking EDOPS…"; a real click loaded it. Not relevant to users.
