"""whgm WO-02: timing of GET /api/profile (lat, lon) on the 50 WO-01 basins, five of them again at Level 8, and the ten sample places.

Run against the local server. A `--reload` server restarts (about 12 s) after any edit of a watched file and a request sent
meanwhile waits for it, so the script first waits until /api/health answers fast three times running. The points are the WO-01
basins' interior points (item1_stage_times_asbuilt.csv). No river lookup is in the route yet (the ten sample places read the
tracked stopgap rows). Output: output/edop/whgmodal/wo02/route_times.csv. The calls pass src=ui_aux.
Usage: python -m scripts.edop.whgmodal.whgm_wo02_time_route
"""
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.edop.whg import wo03_common as C

BASE = 'http://localhost:8000'
OUT = Path(__file__).resolve().parents[3] / 'output' / 'edop' / 'whgmodal' / 'wo02'


def get(path, **p):
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(f'{BASE}{path}?{urllib.parse.urlencode(dict(p, src="ui_aux"))}', timeout=180) as r:
            body, code = r.read(), r.status
    except urllib.error.HTTPError as e:
        body, code = e.read(), e.code
    return time.perf_counter() - t0, code, len(body)


def wait_quiet():
    fast = 0
    while fast < 3:
        try:
            fast = fast + 1 if get('/api/health')[0] < 0.2 else 0
        except OSError:
            fast = 0
        time.sleep(1.5)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wait_quiet()
    base = pd.read_csv(OUT.parent / 'wo01' / 'item1_stage_times_asbuilt.csv')[['hid', 'lat', 'lon', 'kind']]
    todo = [(f'basin {int(h)}', k, 6, la, lo) for h, la, lo, k in base.itertuples(index=False)]
    todo += [(f'basin {int(h)} L8', k, 8, la, lo) for h, la, lo, k in base.head(5).itertuples(index=False)]
    todo += [(n, 'sample', 6, la, lo) for n, (la, lo) in C.PLACES.items()]
    get('/api/profile', lat=41.72, lon=44.79, level=6)             # one request first; not counted
    rows = []
    for label, kind, level, lat, lon in todo:
        t, code, size = get('/api/profile', lat=lat, lon=lon, level=level, name=label)
        rows.append(dict(label=label, kind=kind, level=level, status=code, seconds=t, kb=size / 1024))
        print(f'{label:24s} L{level} http {code} {t:5.2f}s {size / 1024:6.1f} KB', flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'route_times.csv', index=False)
    ok = df[df.status == 200]
    for name, g in (('50 WO-01 basins, Level 6', ok[(ok.kind != 'sample') & (ok.level == 6)]), ('5 of them, Level 8', ok[ok.level == 8]),
                    ('ten sample places', ok[ok.kind == 'sample'])):
        s = g.seconds
        print(f'{name}: n {len(g)} | median {s.median():.2f}s p90 {np.quantile(s, 0.9):.2f}s max {s.max():.2f}s | size median {g.kb.median():.0f} KB, max {g.kb.max():.0f} KB')
    print('non-200:', df[df.status != 200][['label', 'status']].to_dict('records'))


if __name__ == '__main__':
    main()
