"""whgm WO-01, item 4: estimate the build time and size of three tables that do not depend on content, for all Level 06 basins:
neighbours (touching basins, shared border km, area), flow (class of each neighbour along next_down) and ecoregion shares
(each ecoregion's share of the basin, from geom_valid). Estimate only: nothing is built or written.

Method: a random sample of 300 Level 06 basins (md5 order of the id); per basin, the time of the generator's own request-time
step (ring_now.neighbours, flow_now.flow, wo08_units.eco_shares) and the number of rows it yields. The total is the per-basin
mean times 16,397 (one basin at a time, so an upper bound for a set-wise build, which is not measured). Size: row payload from
pg_column_size plus 24 bytes tuple header and 4 bytes item pointer (alignment ignored); a primary-key index is not counted.

Usage: python -m scripts.edop.whgmodal.whgm_wo01_estimate_tables
"""
import time

import numpy as np

from scripts.edop.whg import wo08_units as U
from scripts.edop.whgmodal import flow_now as FN
from scripts.edop.whgmodal import ring_now as RN
from scripts.shared.db_utils import db_connect

N_SAMPLE = 300


def main():
    conn = db_connect()
    n_all = conn.execute('SELECT count(*) FROM public.basin06').fetchone()[0]
    ids = [int(r[0]) for r in conn.execute('SELECT hybas_id FROM public.basin06 ORDER BY md5(hybas_id::text) LIMIT %s', (N_SAMPLE,)).fetchall()]
    U.invalid_ids(conn)
    FN.topology(conn)
    t = {k: [] for k in ('neighbours', 'flow', 'eco')}
    n = {k: [] for k in t}
    for h in ids:
        t0 = time.perf_counter(); nbs = RN.neighbours(conn, h); t['neighbours'].append(time.perf_counter() - t0); n['neighbours'].append(len(nbs))
        t0 = time.perf_counter(); FN.flow(conn, h, [x[0] for x in nbs]); t['flow'].append(time.perf_counter() - t0); n['flow'].append(len(nbs))
        t0 = time.perf_counter(); sh = U.eco_shares(conn, h); t['eco'].append(time.perf_counter() - t0); n['eco'].append(len(sh))
    sz = lambda sql: conn.execute(f'SELECT pg_column_size({sql})').fetchone()[0] + 24 + 4
    row_bytes = dict(neighbours=sz('ROW(1::bigint, 1::bigint, 1::real, 1::real)'), flow=sz("ROW(1::bigint, 1::bigint, 'dnN'::text)"),
                     eco=sz("ROW(1::bigint, 1::int, 1::real)"))
    print(f'sample {len(ids)} of {n_all} basins')
    print(f'{"table":12s} {"rows/basin":>10s} {"ms mean":>8s} {"ms p90":>8s} {"ms max":>8s} {"build, one at a time":>22s} {"rows total":>11s} {"size":>9s}')
    for k, label in (('neighbours', 'neighbours'), ('flow', 'flow'), ('eco', 'ecoregion shares')):
        a, c = np.array(t[k]), np.array(n[k])
        tot_s = a.mean() * n_all
        rows = c.mean() * n_all
        print(f'{label:16s} {c.mean():6.2f} {1000 * a.mean():8.2f} {1000 * np.quantile(a, 0.9):8.2f} {1000 * a.max():8.1f} '
              f'{tot_s / 60:15.1f} min {rows:11,.0f} {rows * row_bytes[k] / 1e6:7.1f} MB')
    tot = sum(np.mean(t[k]) for k in t) * n_all
    print(f'all three: {tot / 60:.1f} min on this machine, one basin at a time')


main()
