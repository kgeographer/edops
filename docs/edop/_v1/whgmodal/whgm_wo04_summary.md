# whgm WO-04 summary: the Level 6 profile store

**Closed 5 Dec 2026.** Branch `larder` (not pushed, not merged). Detail: `whgm_wo04_results.md`.

## Outcome
Facts are now stored per Level 6 basin (schema `profile`) and `/api/profile` reads them. Wording and rules are unchanged; the text is still written on each request.

| First request, on the server (52 points) | median | p90 | slowest |
|---|---|---|---|
| Before | 2.62 s | 2.84 s | 3.38 s |
| From the store | **0.34 s** | **0.49 s** | **0.80 s** |

**Same text:** 252 cases, no differences, against the code from before the work order (laptop) and between store and live (server).

## Done
- Tables built (41 min, about 100 MB) and loaded on the server as an addition; `point_elevation` empty there.
- A basin not in the store is computed as before. Every response says `store_fallback` (true or false) and `store_built`. `EDOPS_PROFILE_STORE=off` switches the store off.
- Point elevations are saved, so a repeat request spends no API call.
- Rebuild script for all tables or one; level is a parameter but only 6 is accepted.
- Register rows: elevation API capacity, EDOPS's own elevation data, Level 06 written into the code, rebuild on a rule change, relief position unused.
- Full suite 1110 passed, 60 skipped. After the later changes (`store_fallback`, `store_built`, failed lookups not cached) the non-browser tests were rerun: 990 passed, 61 skipped; the browser tests were not. The new alpha smoke test passes only once the store code is deployed.

## Gate (Karl)
Whether the store goes to the alpha, on the server figures and text check above. **The alpha is unchanged** (`01541dd`).

If yes, a deploy needs: merge `larder` into `v1`, push, pull on the alpha tree, set `EDOPS_PROFILE_RIVERS_TIMEOUT_MS=2000`, rebuild and rsync the docs site (the API guide changed), restart, purge the `/api/` cache, smoke test. The tables are already on the server. This also carries the river timeout fix (`2567eab`), which is not on the alpha.

## Needs attention
- After any change to the signature, the engine's status rule or the source tables, the store must be rebuilt and reloaded; the build date shows an old store but nothing detects one.
- OpenTopoData's limits could not be observed from the server; they are its published figures.
- Two simultaneous calls for a new place can both miss the saved elevation.
- Existing engine behaviour: karst or wetland at 1% is flagged `outside_active_domain` (not changed; register row).
- Failed elevation lookups are no longer cached, so during an outage of both services each request waits on them.
- Basins with no neighbours, ecoregion area or river reach are islands, small coastal basins and lake basins (checked).
- `~/whg_dumps` on the server (code copy, dumps, including 4 Dec's) and on the laptop is still to be removed.

## Level 8: not delivered (an aside; full note at the end of the results file)
**For Opus, for the draft response to Stephen, which Opus and Karl write.** WHG will request Level 8; the route returns the Level 6 parent's profile and says so. Level 8 is not built or tested. A test is to follow WO-04. Template sign-off is still pending, and the Level 8 template will differ. Rough build size: about 8 hours and 1.2 GB if it scaled straight (not an estimate). The engineering is modest; whether the text is right at Level 8's much smaller basins is the open question.
