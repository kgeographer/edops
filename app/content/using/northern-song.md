# Northern Song Expansion

{figures 01a=962 CE 01b=970 CE 01c=980 CE: The Northern Song territory at three dates, aridity painted per basin, with the states absorbed in each decade outlined and labeled}

In an early experiment joining historical polity boundaries to EDOPS, the territory of the Northern Song was mapped at three dates with aridity painted on every basin inside it. The maps showed a striking transition: in eighteen years the state grew from a drier northern core into the humid south. This page shows what lies beneath those three maps, step by step.

The polity boundaries used here come from EDOPS's stored copy of Cliopatria and are reached through the Dashboard. They are not available through the public API, which serves signatures and profiles for points and basins.

## The question

What was the environmental character of the territory the Northern Song gained between 962 and 980 CE, and how did the state's environmental footing change as it grew?

## Background and goals

**The expansion.** The Song dynasty was founded in 960, when Zhao Kuangyin, a general of the Later Zhou, took the throne as Emperor Taizu, with his capital at Kaifeng. Over the next two decades the Song absorbed the states around it: Jingnan in 963 and Later Shu (in present-day Sichuan) in 965; then Southern Han (centered on Guangzhou) in 971, Southern Tang (centered on Nanjing) in 975, Wuyue (centered on Hangzhou) in 978, and Northern Han, in the north, in 979. <span class="ph-inline">this section awaits review by a historian of the period</span>

What changed with the conquests was not only the size of the state but where it lay. A state based on the North China Plain took in the Yangtze valley, Sichuan and the southeast coast. A historian might ask what that wetter footing meant for the state's revenue, agriculture, transport and administration. Rice is one thread: in the following century, early-ripening varieties introduced from Champa spread through the south, and agricultural output and population grew substantially (Ho 1956). That is offered as the kind of question this example can support, not as a finding.

**The data.** Cliopatria, a dataset of historical polity boundaries, records the Northern Song and its neighbors in ten-year rows. It shows the expansion in two stages: the 970 territory adds Jingnan and Later Shu, and the 980 territory adds the four states taken in the 970s. The Song's area grows by the areas of the states it absorbed, within a few hundred square kilometers, in territories of one to three million.

| Date | Territory (km²) | Level 8 basins |
|---|---|---|
| 962 | about 902,000 | 1,212 |
| 970 | about 1,579,000 | 2,030 |
| 980 | about 2,766,000 | 2,848 |

EDOPS joins each territory to the drainage basins inside it, so each can be given a signature. The goal here is to show how a polity's environment can be read from its boundaries at successive dates, and what each stage of expansion added.

## Steps

All maps share one extent and zoom, with the aridity index painted on each basin. Basins are colored individually, so the variety within a territory stays visible rather than being averaged away. In the Dashboard, each polity below can be found with the Polities search and viewed at the slice given.

1. **The Song at 962.** The 962 territory and its signature.

   {figure 02: Dashboard (Polities): Northern Song, 962 slice, map and signature}

2. **The first expansion.** The 962 territory with the two states absorbed in the 960s, Jingnan and Later Shu, outlined beside it. <span class="ph-inline">describe from the figure and the Dashboard: how the two compare with the 962 core</span> A reader following along can view each of the two in the Dashboard at its 962–969 slice, one at a time.

   {figure 03: The 962 territory with Jingnan and Later Shu outlined}

3. **The Song at 970.** The 970 territory and its signature, which now includes what it took in. <span class="ph-inline">what moves in the signature, from the screenshot</span>

   {figure 04: Dashboard (Polities): Northern Song, 970 slice, map and signature}

4. **The second expansion.** The 970 territory with the four states absorbed in the 970s outlined: Southern Tang, Southern Han and Wuyue in the south, and Northern Han in the north. <span class="ph-inline">describe from the figure and the Dashboard: the three southern states against the 970 territory; Northern Han as the exception (small, northern, drier?)</span> Each can be viewed in the Dashboard at its 970–979 slice.

   {figure 05: The 970 territory with Southern Tang, Southern Han, Wuyue and Northern Han outlined}

5. **The Song at 980.** The 980 territory and its signature.

   {figure 06: Dashboard (Polities): Northern Song, 980 slice, map and signature}

   **What each stage added.** The aridity index compares the water a basin receives as precipitation with the water its climate would evaporate; precipitation is the supply alone. Across the expansion the two rise together: the states absorbed in the south were not only less arid but received more rain, roughly half again as much as the 962 core for the states taken in the 960s, and more than double for the southern states taken in the 970s. Northern Han, the one state absorbed in the north, runs the other way.

   | Territory | Basins | Aridity index | Precipitation (mm/yr) |
   |---|---|---|---|
   | Northern Song, 962 | 1,212 | 0.64 | 691 |
   | Jingnan (960s) | 131 | 0.97 | 1,018 |
   | Later Shu (960s) | 945 | 1.02 | 1,009 |
   | Northern Song, 970 | 2,030 | 0.80 | 829 |
   | Southern Tang (970s) | 1,080 | 1.31 | 1,499 |
   | Southern Han (970s) | 388 | 1.33 | 1,665 |
   | Wuyue (970s) | 208 | 1.37 | 1,452 |
   | Northern Han (970s) | 50 | 0.49 | 468 |
   | Northern Song, 980 | 2,848 | 1.02 | 1,119 |

   *Area-weighted means of EDOPS Level 8 basin values (BasinATLAS) over each territory, for basins with data. The aridity index is precipitation divided by potential evapotranspiration: 1.0 means they balance; lower is drier. The Dashboard shows these variables as percentile ranks against all basins worldwide; the table gives the values themselves, for comparing the territories with one another.*

6. **The climate at the time.** The aridity maps describe present-day conditions: how wet each basin is now, compared with other places. They say nothing about whether the 960s and 970s were unusually wet or dry. For that, EDOPS draws on the Last Millennium Reanalysis (LMR), which gives temperature, precipitation and drought as departures from their long-term averages, year by year, in cells of about 2° (some 200 km). In the Dashboard this is the territory's Band T, here for 960 to 980. The two answer different questions: the maps show where the state reached, and LMR shows whether the climate of those years stood out.

   {figure 07: Band T for 960–980: LMR temperature, precipitation and drought for the territory}

   <span class="ph-inline">What does Band T show for 960–980? To be written from the screenshot. Also, possibly: at the LMR cell nearest Kaifeng, the 940s and 950s were the wettest decades of the 10th century, just before the Song.</span>

## What it suggests, and what it can't

**What it shows.** A polity's environmental footing can change quickly as it expands, and the change can be seen and measured from its boundaries and a set of environmental variables. Stepping through the expansion shows where the change came from: which absorbed states brought the wetter land, and in which decade. Each stage added wetter land, the 970s more than the 960s, with Northern Han the one exception.

**Reading it with the data's limits in mind.**

- The aridity values are modern (BasinATLAS), so the maps show where the state reached, measured by present-day climate. LMR adds conditions at the time, but coarsely.
- The territories are Cliopatria's approximations of each state's extent at a date. Actual control was uneven, frontiers were not lines, and Cliopatria records the conquests by decade rather than by year.
- Seeing the expansion move into wetter land is a correspondence. It does not explain the expansion.

## Other polities

Many polities in Cliopatria changed their territory over time, and any of them can be read the same way in the Dashboard: search Polities for a state, step through its slices, and paint a variable of interest at each. The Dashboard shows one slice at a time. The three Northern Song slices: [962](#) · [970](#) · [980](#). <span class="ph-inline">permalinks to supply</span>

## Sources

**Data**

- Bennett, J. S., et al. (2025). Cliopatria – A geospatial database of world-wide political entities from 3400BCE to 2024CE. *Scientific Data* 12: 247. [https://doi.org/10.1038/s41597-025-04516-9](https://doi.org/10.1038/s41597-025-04516-9)
- Linke, S., Lehner, B., Ouellet Dallaire, C., et al. (2019). Global hydro-environmental sub-basin and river reach characteristics at high spatial resolution. *Scientific Data* 6: 283. [https://doi.org/10.1038/s41597-019-0300-6](https://doi.org/10.1038/s41597-019-0300-6) (BasinATLAS)
- Tardif, R., Hakim, G. J., Perkins, W. A., et al. (2019). Last Millennium Reanalysis with an expanded proxy database and seasonal proxy modeling. *Climate of the Past* 15: 1251–1273. [https://doi.org/10.5194/cp-15-1251-2019](https://doi.org/10.5194/cp-15-1251-2019) <span class="ph-inline">citation to check</span>

**History**

- Ho, P.-t. (1956). Early-ripening rice in Chinese history. *Economic History Review* 9(2): 200–218. <span class="ph-inline">citation to check</span>
- Mostern, R. (2011). *"Dividing the Realm in Order to Govern": The Spatial Organization of the Song State (960–1276 CE)*. Harvard University Asia Center. <span class="ph-inline">citation to check</span>
- Twitchett, D., & Smith, P. J. (Eds.). (2009). *The Cambridge History of China, Volume 5, Part One: The Sung Dynasty and Its Precursors, 907–1279*. Cambridge University Press. <span class="ph-inline">citation to check</span>
