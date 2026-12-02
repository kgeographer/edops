"""whgm WO-03 item 2: the live river lookup inside the profile route core, timed, with how often S3.1 and S3.3 speak.

Two sets of points: the 50 WO-01 basins (interior points) and 20 real settlements (the nine Dashboard examples and eleven populated
places of gaz.whg_gaz in a fixed md5 order). Each is run through profile_request.build_profile with rivers on and off (the
EDOPS_PROFILE_RIVERS setting, switched in-process), in one process after a warm-up and a pass that is not counted (so the point elevation, an external call, is cached for both). Reports the whole request with rivers on and
off, the river lookup alone, and per set: S3.1 named, unnamed or silent, S3.3 named, unnamed or none, and the OpenStreetMap credit.

Output: output/edop/whgmodal/wo03/rivers_live.csv. Usage: python -m scripts.edop.whgmodal.whgm_wo03_time_rivers
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from app.settings import settings
from scripts.edop.whg import profile_request as PR
from scripts.edop.whg import wo07_rivers as RV
from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output' / 'edop' / 'whgmodal' / 'wo03'


def classify(rec):
    u = rec['units']
    s31, s33 = u.get('S3.1', {}), u.get('S3.3', {})
    return dict(
        s31=('silent' if not s31.get('ok') else 'named' if (s31.get('note') or '').startswith('tier 1') else 'unnamed'),
        s33=('none' if not s33.get('ok') else 'unnamed' if (s33.get('note') or '').endswith('unnamed') else 'named'),
        credit=bool(u.get('S8.osm', {}).get('ok')))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    from app.main import app
    conn = db_connect()
    base = pd.read_csv(ROOT / 'output' / 'edop' / 'whgmodal' / 'wo01' / 'item1_stage_times_asbuilt.csv')[['hid', 'lat', 'lon']]
    pts = [('wo01', f'basin {int(h)}', float(la), float(lo)) for h, la, lo in base.itertuples(index=False)]
    ex = json.loads((ROOT / 'app' / 'web' / 'dashboard_examples.json').read_text())['settlements']
    pts += [('real', e['label'], float(e['lat']), float(e['lon'])) for e in ex]
    rows = conn.execute("SELECT place_name, lat, lon FROM gaz.whg_gaz WHERE 'P' = ANY(fclasses) AND hybas_id_l06 IS NOT NULL "
                        "ORDER BY md5(place_id::text) LIMIT 11").fetchall()
    pts += [('real', f'{n} (WHG)', float(la), float(lo)) for n, la, lo in rows]

    lookup = {'t': 0.0}
    orig = PR._LiveRivers.get

    def timed_get(self, key):
        t0 = time.perf_counter()
        try:
            return orig(self, key)
        finally:
            lookup['t'] += time.perf_counter() - t0
    PR._LiveRivers.get = timed_get
    out = []
    with TestClient(app):                                   # the app's startup, as a server would have run it
        PR.build_profile(conn, 41.72, 44.79, 6, 'warm-up')
        settings.EDOPS_PROFILE_RIVERS = False
        for group, label, lat, lon in pts:                  # a pass not counted: the point elevation (an external call) is cached for both counted passes
            try:
                PR.build_profile(conn, lat, lon, 6, label)
            except Exception:
                conn.rollback()
        for group, label, lat, lon in pts:
            r = dict(group=group, label=label)
            for mode in ('on', 'off'):
                settings.EDOPS_PROFILE_RIVERS = (mode == 'on')
                lookup['t'] = 0.0
                t0 = time.perf_counter()
                try:
                    rec, _ = PR.build_profile(conn, lat, lon, 6, label)
                except Exception as e:                      # a stage that fails is a finding
                    r.update({f'{mode}_s': None, 'error': f'{type(e).__name__}: {e}'[:120]})
                    conn.rollback()
                    break
                r[f'{mode}_s'] = time.perf_counter() - t0
                if mode == 'on':
                    r['river_s'] = lookup['t']
                    r.update(classify(rec))
            out.append(r)
    settings.EDOPS_PROFILE_RIVERS = True
    PR._LiveRivers.get = orig
    df = pd.DataFrame(out)
    df.to_csv(OUT / 'rivers_live.csv', index=False)
    print('errors:', int(df['error'].notna().sum()) if 'error' in df else 0)
    for name, g in (('50 WO-01 basins', df[df.group == 'wo01']), ('20 real settlements', df[df.group == 'real'])):
        g = g[g['on_s'].notna()]
        q = lambda c: f'{g[c].median():.2f} / {np.quantile(g[c], 0.9):.2f} / {g[c].max():.2f}'
        print(f'\n{name} (n {len(g)}): seconds, median / p90 / max')
        print(f'  whole request, rivers on  {q("on_s")}\n  whole request, rivers off {q("off_s")}\n  river lookup alone        {q("river_s")}')
        print(f'  S3.1: {g.s31.value_counts().to_dict()} | S3.3: {g.s33.value_counts().to_dict()} | OSM credit {int(g.credit.sum())} of {len(g)}')
    print('\nreal settlements with a river sentence:')
    for r in df[(df.group == 'real') & (df.s31 != 'silent')].itertuples():
        print(f'  {r.label}: S3.1 {r.s31}, S3.3 {r.s33}')


main()
