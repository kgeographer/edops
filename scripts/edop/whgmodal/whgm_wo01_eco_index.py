"""whgm WO-01, item 2a: the ecoregion-shares query on the slowest basins of item 1, before and after an index on basin06.hybas_id.

Usage: python -m scripts.edop.whgmodal.whgm_wo01_eco_index [before|after]   ('after' creates idx_basin06_hybas_id if absent)
"""
import sys
import time
from pathlib import Path

import pandas as pd

from scripts.edop.whg import wo08_units as U
from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]
d = pd.read_csv(ROOT / 'output/edop/whgmodal/wo01/item1_stage_times.csv')
slow = d.sort_values('db_ecoregion_shares', ascending=False).head(6)['hid'].tolist()
conn = db_connect()
if sys.argv[1:] == ['after']:
    conn.execute('CREATE INDEX IF NOT EXISTS idx_basin06_hybas_id ON public.basin06 (hybas_id)')
    conn.execute('ANALYZE public.basin06')
    conn.commit()
U.invalid_ids(conn)
for hid in slow:
    ts = []
    for _ in range(2):
        t0 = time.perf_counter(); r = U.eco_shares(conn, hid); ts.append(time.perf_counter() - t0)
    print(hid, 'first %.2fs  second %.2fs' % tuple(ts), len(r), 'ecoregions')
