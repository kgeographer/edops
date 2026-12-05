"""whgm WO-04 items 1 and 7: time a whole profile by stage, in-process, the same way on the laptop and the server.

The route's own code (profile_request.build_profile, to_route_response) with timers around its parts. No app server, no nginx,
no network but the elevation call. Database sessions are read-only. The river time limit is raised so the lookup is timed whole.

Points: the 50 WO-01 basins (an interior point each) plus Cusco and Iquitos, in a CSV made once on the laptop.
  python -m scripts.edop.whgmodal.whgm_wo04_time_stages --make-points POINTS.csv
  python -m scripts.edop.whgmodal.whgm_wo04_time_stages --points POINTS.csv --out TIMES.csv [--limit N]
On the server the file is piped in: python -B - --points ... --out ... < this_file   (from the app tree, PYTHONPATH=.)
"""
import argparse
import logging
import os
import time

# before any connection or settings import
os.environ['PGOPTIONS'] = (os.environ.get('PGOPTIONS', '') + ' -c default_transaction_read_only=on').strip()
os.environ['EDOPS_PROFILE_RIVERS_TIMEOUT_MS'] = '60000'

import pandas as pd

PAUSE_S = 1.1   # between points: OpenTopoData allows one call a second
SLOW_RIVERS = [('Cusco', -13.53, -71.97), ('Iquitos', -3.75, -73.25)]
STAGES = ['elevation', 'store_read', 'signature', 'areas', 'ring_flow', 'rivers', 'eco_shares', 'other_facts', 'rules', 'response', 'rest']


def make_points(path):
    from scripts.edop.whgmodal.whgm_wo01_time_profile import sample_basins
    from scripts.shared.db_utils import db_connect
    with db_connect() as conn:
        rows = [(str(h), la, lo, kind) for h, la, lo, kind in sample_basins(conn, 50)]
    rows += [(n, la, lo, 'slow_rivers') for n, la, lo in SLOW_RIVERS]
    pd.DataFrame(rows, columns=['label', 'lat', 'lon', 'kind']).to_csv(path, index=False)
    print(f'{len(rows)} points -> {path}')


T = {}          # seconds per timer, for the point being timed
INFO = {}


def timed(owner, attr, name):
    f = getattr(owner, attr)

    def w(*a, **k):
        t = time.perf_counter()
        try:
            out = f(*a, **k)
            if name == 'elevation':
                INFO['elev_source'] = out.get('elev_source') or 'failed'
            return out
        finally:
            T[name] = T.get(name, 0.0) + time.perf_counter() - t
    setattr(owner, attr, w)


def install_timers():
    from app.api import routes_common, routes_sandbox
    from app.db import signature
    from scripts.edop.whg import wo04_fill, wo08_units, wo10_profiles
    from scripts.edop.whg import profile_request as PR
    timed(signature, 'get_elevation_point', 'elevation')
    try:                                  # not there in the code from before the store
        from scripts.edop.whgmodal import store_now
        timed(store_now, 'load', 'store_read')
        timed(store_now, 'request_tables', 'store_read')
    except ImportError:
        pass
    timed(routes_common, 'signature', 'signature_all')      # includes elevation
    timed(routes_sandbox, 'areas', 'areas')
    timed(PR, 'fetch_in_process', 'fetch')
    timed(PR, 'request_tables', 'ring_flow')
    timed(PR._LiveRivers, 'get', 'rivers')
    timed(wo08_units, 'eco_shares', 'eco_shares')
    timed(wo04_fill, 'build_facts', 'facts')
    timed(wo04_fill, 'fill_units', 'fill')
    timed(wo10_profiles, 'build_record', 'record')


def one(conn, lat, lon):
    from scripts.edop.whg import profile_request as PR
    T.clear(), INFO.clear()
    t = time.perf_counter()
    rec, moved = PR.build_profile(conn, lat, lon, 6)
    t1 = time.perf_counter()
    PR.to_route_response(rec, 6, moved, None)
    t2 = time.perf_counter()
    conn.rollback()
    g = lambda k: T.get(k, 0.0)
    stored = 'signature_all' not in T      # the profile came from the store: the two calls were not made
    s = dict(elevation=g('elevation'), store_read=g('store_read'), signature=0.0 if stored else g('signature_all') - g('elevation'),
             areas=g('areas'), ring_flow=g('ring_flow'),
             rivers=g('rivers'), eco_shares=g('eco_shares'),
             other_facts=g('facts') - g('rivers') - g('eco_shares') - (g('elevation') + g('areas') if stored else g('fetch'))
             + (0.0 if stored else g('fetch') - g('signature_all') - g('areas')),
             rules=g('fill') + g('record'), response=t2 - t1,
             rest=(t1 - t) - g('store_read') - g('ring_flow') - g('facts') - g('fill') - g('record'),
             total=t2 - t)
    return dict(s, from_store=stored, elev_source=INFO.get('elev_source', 'cached'), rivers_timed_out=rec['rivers_timed_out'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--make-points')
    ap.add_argument('--points')
    ap.add_argument('--out')
    ap.add_argument('--limit', type=int)
    a = ap.parse_args()
    if a.make_points:
        return make_points(a.make_points)
    from app.db.connection import db_connect
    from scripts.edop.whg import wo07_rivers as RV
    RV.load_lookup_tables(logging.getLogger('timing'))       # as the app does at start
    install_timers()
    points = pd.read_csv(a.points, dtype={'label': str})
    if a.limit:
        points = points.head(a.limit)
    rows = []
    with db_connect() as conn:
        print(f'warm-up: {one(conn, 41.72, 44.79)["total"]:.2f}s (not counted)', flush=True)
        for p in points.itertuples():
            time.sleep(PAUSE_S)
            try:
                r = one(conn, p.lat, p.lon)
            except Exception as e:
                conn.rollback()
                r = dict(error=f'{type(e).__name__}: {e}'[:200])
            rows.append(dict(label=p.label, kind=p.kind, **r))
            print(f'{p.label:>12s} {p.kind:11s} ' + (f'total {r["total"]:5.2f}s  elev {r["elevation"]:4.2f}  areas {r["areas"]:4.2f}'
                  f'  rivers {r["rivers"]:4.2f}' if 'total' in r else r['error']), flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(a.out, index=False)
    ok = df[df['total'].notna()]
    num = ok[STAGES + ['total']]
    print(f'\n{len(ok)} of {len(df)} points; seconds')
    print(pd.DataFrame({'median': num.median(), 'p90': num.quantile(0.9), 'max': num.max()}).round(2).to_string())
    print('\nelevation answered by:', ok['elev_source'].value_counts().to_dict(), '| from the store:', int(ok['from_store'].sum()))
    print(f'-> {a.out}')


if __name__ == '__main__':
    main()
