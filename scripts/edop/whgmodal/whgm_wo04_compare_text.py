"""whgm WO-04 item 5: is the text from the store the text of the current route?

Cases: the ten sample places, the 50 WO-01 basins, Cusco, Iquitos and a moved point; Levels 6 and 8; with and without a name;
river time limit off. The whole route response with explain=true is kept for each, less the timestamps; explain.provenance (script
commit stamps) is left out of the comparison.

  python -m scripts.edop.whgmodal.whgm_wo04_compare_text --run store    (first: it asks for the elevations, which are saved)
  python -m scripts.edop.whgmodal.whgm_wo04_compare_text --run live
  PYTHONPATH=. python - --run old < this_file                           (from a copy of the code before the work order)
  python -m scripts.edop.whgmodal.whgm_wo04_compare_text --compare

`old` takes each elevation from profile.point_elevation, so all three runs read the same figure.
"""
import argparse
import json
import logging
import os
import time
from pathlib import Path

import pandas as pd

OUT = Path(os.environ.get('WO04_OUT', 'output/edop/whgmodal/wo04'))
PROFILES = Path('app/static/profiles')
MOVED = ('Pevensey Castle (moved)', 50.772, 0.361)


def cases():
    out = []
    for p in json.loads((PROFILES / 'index.json').read_text()):
        r = json.loads((PROFILES / f"{p['slug']}.json").read_text())
        out.append((p['slug'], r['lat'], r['lon'], r['place']))
    pts = pd.read_csv(OUT / 'points.csv', dtype={'label': str})
    out += [(p.label, p.lat, p.lon, 'Testville') for p in pts.itertuples()]
    out.append((MOVED[0], MOVED[1], MOVED[2], 'Pevensey Castle'))
    return out


def elevation_from_table(lat, lon):
    from app.db.connection import db_connect
    with db_connect() as conn:
        row = conn.execute('SELECT elev, source, dataset, resolution_m FROM profile.point_elevation WHERE lat = %s AND lon = %s',
                           (f'{lat:.5f}', f'{lon:.5f}')).fetchone()
    if row is None:
        return dict(elev_point=None, elev_error='no saved elevation')
    return dict(zip(('elev_point', 'elev_source', 'elev_dataset', 'elev_resolution_m'), row))


def run(which):
    from app.db import signature as S
    from app.db.connection import db_connect
    from app.settings import settings
    from scripts.edop.whg import profile_request as PR
    from scripts.edop.whg import wo07_rivers as RV
    settings.EDOPS_PROFILE_RIVERS, settings.EDOPS_PROFILE_RIVERS_TIMEOUT_MS = True, 600000
    settings.EDOPS_PROFILE_STORE = which == 'store'
    if which == 'old':
        S.get_elevation_point = elevation_from_table
    RV.load_lookup_tables(logging.getLogger('compare'))
    results, t0 = {}, time.perf_counter()
    with db_connect() as conn:
        for i, (label, lat, lon, name) in enumerate(cases(), 1):
            for level in (6, 8):
                if which == 'store':
                    time.sleep(1.1)       # OpenTopoData allows one call a second
                for named in (True, False):
                    key = f'{label} | L{level} | {"name" if named else "no name"}'
                    try:
                        rec, moved = PR.build_profile(conn, lat, lon, level, name if named else None)
                        out = PR.to_route_response(rec, level, moved, name if named else None, explain=True)
                        for k in ('generated', 'citation'):
                            out.pop(k, None)
                        results[key] = json.loads(json.dumps(out, default=str))
                    except Exception as e:
                        results[key] = dict(error=f'{type(e).__name__}: {e}'[:300])
                    conn.rollback()
            if i % 10 == 0:
                print(f'  {which}: {i} places | {time.perf_counter() - t0:.0f}s', flush=True)
    (OUT / f'text_{which}.json').write_text(json.dumps(results, ensure_ascii=False))
    print(f'{which}: {len(results)} cases in {time.perf_counter() - t0:.0f}s')


def differences(a, b, path=''):
    if a == b:
        return []
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted(set(a) | set(b)) for d in differences(a.get(k), b.get(k), f'{path}.{k}')]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, f'{path}[{i}]')]
    return [(path, str(a)[:200], str(b)[:200])]


def compare():
    r = {w: json.loads((OUT / f'text_{w}.json').read_text()) for w in ('old', 'live', 'store')}
    fallbacks = sum(bool(v.get('store_fallback')) for v in r['store'].values())
    for res in r.values():
        for v in res.values():
            v.get('explain', {}).pop('provenance', None)      # script commit stamps: the old copy has no git, and commits moved on
            v.pop('store_built', None)                        # about the store, not the text (old code has neither field)
            v.pop('store_fallback', None)
    base = r['old']
    errors = {k: v['error'] for k, v in base.items() if 'error' in v}
    print(f'cases {len(base)} | raising in the old code {len(errors)}: {sorted({e.split(":")[0] for e in errors.values()})}')
    print('moved points', sum('point_moved' in v for v in base.values()),
          '| with a river sentence', sum(any(u['id'].startswith('S3.1') for u in v.get('units', [])) for v in base.values()),
          '| without an elevation source', sum('error' not in v and not any(u['id'] == 'S1.1b' for u in v.get('units', [])) for v in base.values()),
          '| store fallbacks', fallbacks)
    for w in ('live', 'store'):
        bad = {k: differences(base[k], r[w].get(k)) for k in base}
        bad = {k: v for k, v in bad.items() if v}
        print(f'old against {w}: {len(base) - len(bad)} the same, {len(bad)} differ')
        for k, v in list(bad.items())[:20]:
            print('  ', k, v[:3])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', choices=('store', 'live', 'old'))
    ap.add_argument('--compare', action='store_true')
    a = ap.parse_args()
    compare() if a.compare else run(a.run)
