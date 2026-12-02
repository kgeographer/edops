"""whgm WO-02, item 4: a request-time river lookup (S3.1 the close river, S3.3 a much larger one, with names), measured only.

The lookup is wo07_rivers.point_row (what built the saved river table), run for the 50 WO-01 basins and the ten sample places in
one process. Reports: the one-time loads (the Natural Earth rivers and their spatial index, the OpenStreetMap lines, the Wikidata
labels) with time and memory; the per-point time and where it goes (the HydroRIVERS reach queries, the Natural Earth name
search, the rest); what the lookup gives (S3.1 named, unnamed or silent; S3.3; the OpenStreetMap credit); and, for the ten
sample places, whether the lookup reproduces the saved rows and the stored profiles' river sentences. Nothing is wired in.

Output: output/edop/whgmodal/wo02/item4_rivers.csv. Usage: python -m scripts.edop.whgmodal.whgm_wo02_time_rivers
"""
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.edop.whg import wo03_common as C
from scripts.edop.whg import wo04_fill as W
from scripts.edop.whg import wo07_rivers as RV
from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output' / 'edop' / 'whgmodal' / 'wo02'
PROFILES = ROOT / 'app' / 'static' / 'profiles'


def rss_mb():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss      # bytes on macOS, kilobytes on Linux
    return r / 1e6 if sys.platform == 'darwin' else r / 1e3


def timed(fn, *a, **k):
    t0 = time.perf_counter()
    out = fn(*a, **k)
    return out, time.perf_counter() - t0


def same(a, b):
    """Two table values alike: missing (None, NaN, empty) matches missing; numbers within 1e-6; otherwise equal."""
    miss = lambda v: v is None or v == '' or (isinstance(v, float) and np.isnan(v))
    if miss(a) or miss(b):
        return miss(a) and miss(b)
    try:
        return abs(float(a) - float(b)) < 1e-6
    except (TypeError, ValueError):
        return a == b


def units_for(row):
    """S3.1, S3.3 and S8.osm as the generator fills them from one river row."""
    token = W._COLLECT.set([])
    try:
        ok = lambda text, note=None: dict(ok=True, text=text, why=None, note=note, lines=W._take())
        no = lambda why, na=False: dict(ok=False, text=None, why=why, na=na, lines=W._drop())
        return RV.fill_river_units(dict(river=row), ok, no)
    finally:
        W._COLLECT.reset(token)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    conn = db_connect()
    conn.execute('SET statement_timeout = 120000')
    base = rss_mb()
    _, t_ne = timed(RV._ne)
    ne_mb = rss_mb() - base
    base = rss_mb()
    _, t_osm = timed(RV.osm_km, 'Q0', 0.0, 0.0)
    osm_mb = rss_mb() - base
    _, t_lab = timed(RV.labels)
    print(f'one-time loads: Natural Earth rivers + index {t_ne:.2f}s (+{ne_mb:.0f} MB); OSM lines {t_osm:.2f}s (+{osm_mb:.0f} MB); '
          f'Wikidata labels {t_lab:.3f}s ({len(RV.labels())} labels)')

    acc = {'reach_sql': 0.0, 'ne_nearest': 0.0}
    orig_reach, orig_ne = RV._reach, RV.ne_nearest

    def reach(*a, **k):
        t0 = time.perf_counter(); out = orig_reach(*a, **k); acc['reach_sql'] += time.perf_counter() - t0; return out

    def ne(*a, **k):
        t0 = time.perf_counter(); out = orig_ne(*a, **k); acc['ne_nearest'] += time.perf_counter() - t0; return out
    RV._reach, RV.ne_nearest = reach, ne

    base_pts = pd.read_csv(OUT.parent / 'wo01' / 'item1_stage_times_asbuilt.csv')[['hid', 'lat', 'lon']]
    pts = [(f'basin {int(h)}', 'wo01', float(la), float(lo)) for h, la, lo in base_pts.itertuples(index=False)]
    pts += [(n, 'sample', la, lo) for n, (la, lo) in C.PLACES.items()]
    saved = RV.load_table() if RV.RIVERS_CSV.exists() else {}
    stored = {r['place']: r for r in (json.loads((PROFILES / f'{p["slug"]}.json').read_text())
                                      for p in json.loads((PROFILES / 'index.json').read_text()))}
    rows = []
    for label, group, lat, lon in pts:
        acc.update(reach_sql=0.0, ne_nearest=0.0)
        row, t = timed(RV.point_row, conn, lat, lon, label, group)
        U, t_fill = timed(units_for, row)
        d = dict(label=label, group=group, total_s=t, reach_s=acc['reach_sql'], ne_s=acc['ne_nearest'], fill_s=t_fill,
                 s31=('named' if U['S3.1']['ok'] and 'tier 1' in (U['S3.1'].get('note') or '') else
                      'unnamed' if U['S3.1']['ok'] else 'silent'),
                 s33=('named' if U['S3.3']['ok'] and 'named' in (U['S3.3'].get('note') or '') and 'unnamed' not in (U['S3.3'].get('note') or '') else
                      'unnamed' if U['S3.3']['ok'] else 'none'),
                 osm_credit=bool(U.get('S8.osm', {}).get('ok')), hid=row.get('hid'))
        if group == 'sample':
            old = saved.get(RV.key(lat, lon))
            same_row = old is not None and all(same(old[f], row.get(f)) for f in RV.FIELDS if f not in ('label', 'group'))
            rec = stored.get(label)
            texts = {u: (rec['units'].get(u) or {}).get('text') for u in ('S3.1', 'S3.3')} if rec else {}
            same_text = rec is not None and all(U[u]['text'] == texts[u] for u in ('S3.1', 'S3.3'))
            d.update(same_row=same_row, same_text=same_text)
        rows.append(d)
    RV._reach, RV.ne_nearest = orig_reach, orig_ne
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'item4_rivers.csv', index=False)

    w = df[df.group == 'wo01']
    for name, g in (('50 WO-01 basins', w), ('ten sample places', df[df.group == 'sample'])):
        print(f'\n{name}: per point (s), median / p90 / max')
        for col, lab in (('total_s', 'whole lookup'), ('reach_s', '  HydroRIVERS reach queries'), ('ne_s', '  Natural Earth name search'), ('fill_s', 'sentences (name checks)')):
            print(f'  {lab:30s} {g[col].median():6.3f} / {g[col].quantile(0.9):6.3f} / {g[col].max():6.3f}')
        print(f'  S3.1: {g.s31.value_counts().to_dict()} | S3.3: {g.s33.value_counts().to_dict()} | OSM credit shown: {int(g.osm_credit.sum())} of {len(g)}')
    s = df[df.group == 'sample']
    print(f'\nsample places: lookup reproduces the saved row: {int(s.same_row.sum())} of {len(s)}; '
          f'the stored profile\'s S3.1 and S3.3 text: {int(s.same_text.sum())} of {len(s)}')
    for r in s[~(s.same_row & s.same_text)].itertuples():
        print(f'  differs: {r.label} (row {r.same_row}, text {r.same_text})')


if __name__ == '__main__':
    main()
