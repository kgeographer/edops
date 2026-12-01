"""whgm WO-01, item 2b: ring rows built at request time (ring_now.py) against the saved wo06_ring_values.csv, for every
basin the saved table covers. Compares what the rules read: the neighbours with a shared border, member areas, and each
member's value per variable as member_values() returns it (relief included). Also the neighbour counts the generator takes
from q1_pairs.csv (n_nb, point contacts). Times the new path per basin.

Usage: python -m scripts.edop.whgmodal.whgm_wo01_ring_compare
"""
import time

import numpy as np
import pandas as pd

from scripts.edop.whg import wo03_common as C
from scripts.edop.whg import wo06_rings as R
from scripts.edop.whgmodal import ring_now as N
from scripts.shared.db_utils import db_connect


def main():
    conn = db_connect()
    saved = R.load_table()
    pairs = pd.read_csv(C.OUT / 'q1_pairs.csv', dtype={'tag': str})
    used = set(R.MEAS.values()) | {'relief'}
    bad_nb, bad_area, bad_val, bad_pairs, n_vals, times, examples = 0, 0, 0, 0, 0, [], []
    for core, df in saved.items():
        t0 = time.perf_counter()
        nbs = N.neighbours(conn, core)
        new = N.ring_rows(conn, core, nbs)
        times.append(time.perf_counter() - t0)
        a_nb = set(df[(df.role == 'neighbour') & (df.shared_km > 0)].member.astype(int))
        b_nb = set(new[(new.role == 'neighbour') & (new.shared_km > 0)].member.astype(int))
        if a_nb != b_nb:
            bad_nb += 1
            examples.append(f'{core}: neighbours differ: only saved {sorted(a_nb - b_nb)}, only new {sorted(b_nb - a_nb)}')
        a_ar = df.drop_duplicates('member').set_index('member')['area_km2'].to_dict()
        b_ar = new.drop_duplicates('member').set_index('member')['area_km2'].to_dict()
        if any(abs(a_ar[m] - b_ar.get(m, np.nan)) > 0.05 or m not in b_ar for m in a_ar):
            bad_area += 1
        Va, Vb = R.member_values(df), R.member_values(new)
        for var in used:
            da, db = Va.get(var, {}), Vb.get(var, {})
            for m in set(da) | set(db):
                n_vals += 1
                x, y = da.get(m), db.get(m)
                if x is None or y is None or abs(x - y) > 1e-6 * max(1.0, abs(x)):
                    bad_val += 1
                    if len(examples) < 12:
                        examples.append(f'{core} member {m} {var}: saved {x}, new {y}')
        p = pairs[pairs.core_id == core].drop_duplicates('nb_id')
        if len(p) and ((p.shared_km > 0).sum() != sum(s > 0 for _, _, s in nbs) or (p.shared_km == 0).sum() != sum(s == 0 for _, _, s in nbs)):
            bad_pairs += 1
    t = np.array(times)
    print(f'{len(saved)} basins | neighbour sets differ: {bad_nb} | areas differ: {bad_area} | values compared {n_vals}, differ {bad_val} | '
          f'pair counts differ (of {pairs.core_id.nunique()} with pairs): {bad_pairs}')
    print(f'time per basin: median {np.median(t):.3f}s  p90 {np.quantile(t, 0.9):.3f}s  max {t.max():.3f}s')
    print('\n'.join(examples[:12]))


main()
