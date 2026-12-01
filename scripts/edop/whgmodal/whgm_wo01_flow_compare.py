"""whgm WO-01, item 2c: flow classes at request time (flow_now.py) against flow_real in the saved q2_flow_pairs.csv, for
every saved pair. Times the topology load and the classification per core.

Usage: python -m scripts.edop.whgmodal.whgm_wo01_flow_compare
"""
import time

import numpy as np
import pandas as pd

from scripts.edop.whg import wo03_common as C
from scripts.edop.whgmodal import flow_now as FN
from scripts.shared.db_utils import db_connect


def main():
    conn = db_connect()
    saved = pd.read_csv(C.OUT / 'q2_flow_pairs.csv', dtype={'tag': str}).drop_duplicates(['core_id', 'nb_id'])
    t0 = time.perf_counter()
    FN.topology(conn)
    t_load = time.perf_counter() - t0
    diff, times = [], []
    for core, g in saved.groupby('core_id'):
        t0 = time.perf_counter()
        got = FN.flow(conn, core, g['nb_id'])
        times.append(time.perf_counter() - t0)
        diff += [(core, n, f, got[int(n)]) for n, f in zip(g['nb_id'], g['flow_real']) if got[int(n)] != f]
    t = np.array(times)
    print(f'{len(saved)} pairs, {saved.core_id.nunique()} cores | classes differ: {len(diff)} | topology load {t_load:.2f}s | '
          f'per core: median {1000 * np.median(t):.2f} ms, max {1000 * t.max():.2f} ms')
    for d in diff[:10]:
        print('  core %d neighbour %d: saved %s, new %s' % d)


main()
