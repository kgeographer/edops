"""whgm WO-01, item 1: time the profile generator, as built, on Level 06 basins outside the sample set.

Sample: 50 Level 06 basins that are in none of the generator's saved tables (pairs, flow, ring, river) and are not one of the
ten sample places: 10 coastal, 10 large (top decile of sub_area), 30 others, each chosen by md5 of the id so the set is
reproducible. The point is a point inside the basin (ST_PointOnSurface).

Per basin the script runs the generator's own path (W.build_facts, W.fill_units, P.build_record) against the local server and
records, per stage: the two app calls (/api/signature, /api/areas), each database lookup (by what it is for), the rules, the
record. The generator files are not changed: timers wrap W.get_json and the connection. Units that could not be filled are
listed with their reason.

Output: output/edop/whgmodal/wo01/item1_stage_times.csv and item1_units.csv.
Usage: python -m scripts.edop.whgmodal.whgm_wo01_time_profile [N] [tag] [now]
(the local server must be running; tag goes into the output names; now: pairs, flow and ring built at request time)
"""
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.edop.whg import wo03_common as C
from scripts.edop.whg import wo04_fill as W
from scripts.edop.whg import wo06_rings as R
from scripts.edop.whg import wo07_rivers as RV
from scripts.edop.whg import wo10_profiles as P
from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output' / 'edop' / 'whgmodal' / 'wo01'

# What each database lookup is for, by a distinctive piece of its SQL (first match wins).
SQL_KINDS = [
    (r'Ecoregions2017" WHERE ST_Intersects', 'db_point_ecoregion'),
    (r'sub_area::float8', 'db_sub_area'),
    (r'eco_wikitext', 'db_eco_wiki'),
    (r'oneearth_slug', 'db_oneearth_slug'),
    (r'lu_glc', 'db_land_cover'),
    (r'clz_cl_smj|lu_clz', 'db_climate_zone'),
    (r'lka_pc_sse', 'db_lake_share'),
    (r'ST_IsValid', 'db_invalid_ecoregions'),
    (r'ST_Boundary|ne_coastline|coast', 'db_coast'),
    (r'Ecoregions2017', 'db_ecoregion_shares'),
]


class TimedConn:
    """Passes everything to a real connection and adds the time of each execute to a bucket named for what the SQL is for."""

    def __init__(self, conn):
        self._c, self.t = conn, {}

    def execute(self, sql, *a, **k):
        kind = 'db_other'
        for pat, name in SQL_KINDS:
            if re.search(pat, sql if isinstance(sql, str) else str(sql)):
                kind = name
                break
        t0 = time.perf_counter()
        try:
            return self._c.execute(sql, *a, **k)
        finally:
            self.t[kind] = self.t.get(kind, 0.0) + time.perf_counter() - t0

    def __getattr__(self, name):
        return getattr(self._c, name)


def sample_basins(conn, n=50, n_coast=10, n_large=10):
    """[(hybas_id, lat, lon, kind)], outside every saved table and the ten sample places."""
    pairs = pd.read_csv(C.OUT / 'q1_pairs.csv', dtype={'tag': str})
    flow = pd.read_csv(C.OUT / 'q2_flow_pairs.csv', dtype={'tag': str})
    ring = R.load_table()
    excl = set(pairs['core_id']) | set(flow['core_id']) | set(ring)
    rows = conn.execute('SELECT hybas_id, coast, sub_area::float8, ST_Y(ST_PointOnSurface(geom)), ST_X(ST_PointOnSurface(geom)), '
                        'md5(hybas_id::text) FROM public.basin06').fetchall()
    df = pd.DataFrame(rows, columns=['hid', 'coast', 'area', 'lat', 'lon', 'md5'])
    for name, (lat, lon) in C.PLACES.items():       # the sample places' own basins
        r = conn.execute('SELECT hybas_id FROM public.basin06 WHERE ST_Intersects(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) LIMIT 1', (lon, lat)).fetchone()
        if r:
            excl.add(int(r[0]))
    df = df[~df['hid'].isin(excl)].sort_values('md5')
    n_coast, n_large = min(n_coast, n // 5), min(n_large, n // 5)
    big = df[df['area'] >= df['area'].quantile(0.9)]
    coast = df[(df['coast'] == 1) & ~df['hid'].isin(big['hid'])]
    out = [(*r, 'large') for r in big.head(n_large)[['hid', 'lat', 'lon']].itertuples(index=False)]
    out += [(*r, 'coastal') for r in coast.head(n_coast)[['hid', 'lat', 'lon']].itertuples(index=False)]
    taken = {o[0] for o in out}
    rest = df[~df['hid'].isin(taken)]
    out += [(*r, 'other') for r in rest.head(n - len(out))[['hid', 'lat', 'lon']].itertuples(index=False)]
    return [(int(h), float(la), float(lo), k) for h, la, lo, k in out]


def now_tables(conn, lat, lon, rivers):
    """The generator's pairs, flow and ring inputs for one point, built at request time (items 2b, 2c) instead of read from the
    saved tables: (pairs, flow, ring, rivers) in the shapes build_facts takes. Rivers stay the saved table (not in item 2)."""
    from scripts.edop.whgmodal import flow_now as FN
    from scripts.edop.whgmodal import ring_now as RN
    r = conn.execute('SELECT hybas_id FROM public.basin06 WHERE ST_Intersects(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) LIMIT 1',
                     (lon, lat)).fetchone()
    if r is None:
        return pd.DataFrame(columns=['core_id', 'nb_id', 'shared_km']), pd.DataFrame(columns=['core_id', 'nb_id', 'flow_real']), {}, rivers
    hid = int(r[0])
    nbs = RN.neighbours(conn, hid)
    pairs = pd.DataFrame([dict(core_id=hid, nb_id=h, shared_km=s) for h, _, s in nbs], columns=['core_id', 'nb_id', 'shared_km'])
    fl = FN.flow(conn, hid, [h for h, _, _ in nbs])
    flow = pd.DataFrame([dict(core_id=hid, nb_id=h, flow_real=c) for h, c in fl.items()], columns=['core_id', 'nb_id', 'flow_real'])
    return pairs, flow, {hid: RN.ring_rows(conn, hid, nbs)}, rivers


def time_one(lat, lon, conn_t, tables, now=False):
    """Stage times (s) for one profile request as the generator builds it, and the filled units. now: pairs, flow and ring
    are built at request time (timed as now_ring_flow) instead of taken from the saved tables."""
    t_now = 0.0
    if now:
        t0 = time.perf_counter()
        tables = now_tables(conn_t._c, lat, lon, tables[3])
        t_now = time.perf_counter() - t0
    pairs, flow, ring, rivers = tables
    app = {}
    orig = W.get_json

    def timed(path, **params):
        t0 = time.perf_counter()
        try:
            return orig(path, **params)
        finally:
            app['app_' + path.rsplit('/', 1)[-1]] = app.get('app_' + path.rsplit('/', 1)[-1], 0.0) + time.perf_counter() - t0
    W.get_json = timed
    conn_t.t.clear()
    try:
        t0 = time.perf_counter()
        F = W.build_facts(lat, lon, conn_t, pairs, flow, ring=ring, rivers=rivers)
        t_facts = time.perf_counter() - t0
    finally:
        W.get_json = orig
    t0 = time.perf_counter()
    U = W.fill_units(F)
    t_fill = time.perf_counter() - t0
    t0 = time.perf_counter()
    rec = P.build_record('x', F, U, '2026-12-01')
    t_rec = time.perf_counter() - t0
    st = dict(app)
    st.update(conn_t.t)
    st['facts_total'] = t_facts
    st['facts_other'] = t_facts - sum(st.get(k, 0.0) for k in list(st) if k.startswith(('app_', 'db_')))
    st['fill_units'] = t_fill
    st['build_record'] = t_rec
    st['now_ring_flow'] = t_now
    st['total'] = t_now + t_facts + t_fill + t_rec
    return st, F, U, rec


def main(n=50, tag='', now=False):
    OUT.mkdir(parents=True, exist_ok=True)
    conn = db_connect()
    tables = (pd.read_csv(C.OUT / 'q1_pairs.csv', dtype={'tag': str}), pd.read_csv(C.OUT / 'q2_flow_pairs.csv', dtype={'tag': str}),
              R.load_table(), RV.load_table() if RV.RIVERS_CSV.exists() else None)
    sample = sample_basins(conn, n)
    ct = TimedConn(conn)
    name, (wlat, wlon) = next(iter(C.PLACES.items()))
    t0 = time.perf_counter()
    time_one(wlat, wlon, ct, tables, now)                 # warm-up: the invalid-ecoregion list, connection, caches
    print(f'warm-up ({name}): {time.perf_counter() - t0:.1f}s', flush=True)
    rows, units = [], []
    for i, (hid, lat, lon, kind) in enumerate(sample, 1):
        try:
            st, F, U, rec = time_one(lat, lon, ct, tables, now)
        except Exception as e:                              # a stage that fails is a finding
            rows.append(dict(hid=hid, kind=kind, lat=lat, lon=lon, error=f'{type(e).__name__}: {e}'[:200]))
            print(f'{i:2d} {hid} {kind}: FAILED {type(e).__name__}: {e}', flush=True)
            continue
        got = F.get('hid')
        rows.append(dict(hid=hid, kind=kind, lat=lat, lon=lon, resolved_hid=got, no_basin=rec['no_basin'], **st))
        for uid, u in U.items():
            if not u['ok']:
                units.append(dict(hid=hid, unit=uid, na=bool(u.get('na')), why=u['why']))
        print(f'{i:2d} {hid} {kind:8s} total {st["total"]:5.1f}s  sig {st.get("app_signature", 0):4.1f}  areas {st.get("app_areas", 0):4.1f}  '
              f'eco {st.get("db_ecoregion_shares", 0):4.1f}  not-filled {sum(1 for u in units if u["hid"] == hid)}', flush=True)
    df, du = pd.DataFrame(rows), pd.DataFrame(units)
    df.to_csv(OUT / f'item1{tag}_stage_times.csv', index=False)
    du.to_csv(OUT / f'item1{tag}_units.csv', index=False)
    num = df.select_dtypes('number').drop(columns=['hid', 'lat', 'lon', 'resolved_hid'], errors='ignore')
    summ = pd.DataFrame({'median': num.median(), 'mean': num.mean(), 'p90': num.quantile(0.9), 'max': num.max()}).round(2)
    print('\n' + summ.to_string())
    print('\nunits not filled, by unit and reason (count of basins):')
    if len(du):
        print(du.groupby(['unit', 'why']).size().sort_values(ascending=False).head(30).to_string())


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 50, sys.argv[2] if len(sys.argv) > 2 else '', 'now' in sys.argv[3:])
