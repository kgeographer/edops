"""whgm WO-01, item 3: WHG's other call, GET /api/signature?scope=basin, timed at Level 06 and Level 08.

Five of the 50 item-1 basins that GEDA's cells cover (picked for spread in size and cell count), each at both levels, in three
cases: bands A-E alone; ABCDET with a 100-year span (1500-1599); ABCDET with a 500-year span (1100-1599). Both spans lie inside
GEDA's years (1000-2020) and LMR's (0-2000). Each request is made three times; the first of the three, and the median, are kept.
Records the response size and the Band T state (the T block's _status, GEDA's status or reason).

Warm (default): the basin's own interior point, repeated; the route's in-process cache of point elevation (512 entries, keyed
on the point) is warm after the first call. Cold ('cold' argument): a fresh interior point for every request, so the elevation
lookup (an external call) is never cached, as for a new place from WHG; the Level 08 basin then varies with the point.

Output: output/edop/whgmodal/wo01/item3_signature_times.csv (item3_cold_signature_times.csv for cold). The local server must be running; the calls are logged to the local
public.query_log as untagged API calls.
Usage: python -m scripts.edop.whgmodal.whgm_wo01_time_signature [cold]
"""
import json
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

BASE = 'http://localhost:8000'
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output' / 'edop' / 'whgmodal' / 'wo01'
BASINS = [3060238050, 3060629610, 4060477710, 3060495710, 4060911950]    # item-1 basins with 47, 20, 19, 10 and 8 GEDA cells
CASES = [('A-E', dict(bands='ABCDE')),
         ('T 100 y', dict(bands='ABCDET', from_year=1500, to_year=1599)),
         ('T 500 y', dict(bands='ABCDET', from_year=1100, to_year=1599))]
REPS = 3


def get(lat, lon, level, **p):
    url = f'{BASE}/api/signature?{urllib.parse.urlencode(dict(scope="basin", lat=lat, lon=lon, level=level, **p))}'
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=180) as r:
            body = r.read()
            code = r.status
    except urllib.error.HTTPError as e:
        body, code = e.read(), e.code
    return time.perf_counter() - t0, code, body


def band_t_state(body):
    try:
        t = json.loads(body).get('signature_bands', {}).get('T')
    except ValueError:
        return None, None
    if not t:
        return None, None
    g = t.get('geda_scpdsi') or {}
    return t.get('_status'), g.get('status') + (f":{g['reason']}" if g.get('reason') else '') if g else None


def main():
    import pandas as pd
    from scripts.shared.db_utils import db_connect
    conn = db_connect()
    pts = {int(h): (float(la), float(lo)) for h, la, lo in
           conn.execute('SELECT hybas_id, ST_Y(ST_PointOnSurface(geom)), ST_X(ST_PointOnSurface(geom)) FROM public.basin06 WHERE hybas_id = ANY(%s)', (BASINS,)).fetchall()}
    cold = 'cold' in sys.argv[1:]
    fresh = {}
    if cold:        # 2 levels x 3 cases x REPS fresh interior points per basin, seeded so the set is reproducible
        for hid in BASINS:
            r = conn.execute('SELECT ST_Y((d).geom), ST_X((d).geom) FROM (SELECT ST_Dump(ST_GeneratePoints(geom, %s, %s)) AS d FROM public.basin06 WHERE hybas_id = %s) q',
                             (2 * len(CASES) * REPS, hid % 100003, hid)).fetchall()
            fresh[hid] = [(float(a), float(b)) for a, b in r]
    get(*pts[BASINS[0]], 6, bands='ABCDE')                      # warm-up
    rows = []
    for hid in BASINS:
        lat, lon = pts[hid]
        k = 0
        for level in (6, 8):
            for name, p in CASES:
                ts, code, size, st = [], None, None, (None, None)
                for _ in range(REPS):
                    if cold:
                        lat, lon = fresh[hid][k]
                        k += 1
                    t, code, body = get(lat, lon, level, **p)
                    ts.append(t)
                    size = len(body)
                    st = band_t_state(body) if 'T' in p['bands'] else (None, None)
                rows.append(dict(hid=hid, level=level, case=name, status=code, first_s=ts[0], median_s=statistics.median(ts), max_s=max(ts),
                                 kb=size / 1024, t_status=st[0], geda=st[1]))
                print(f'{hid} L{level} {name:8s} http {code} first {ts[0]:5.2f}s median {statistics.median(ts):5.2f}s {size / 1024:7.1f} KB  T {st}', flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / ('item3_cold_signature_times.csv' if cold else 'item3_signature_times.csv'), index=False)
    print('\nmedian over the five basins (seconds), first-of-three and median-of-three:')
    print(df.groupby(['level', 'case'])[['first_s', 'median_s', 'max_s', 'kb']].agg(['median', 'max']).round(2).to_string())


main()
