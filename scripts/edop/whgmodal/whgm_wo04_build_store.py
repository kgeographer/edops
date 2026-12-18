"""whgm WO-04: build the profile store (schema `profile`). All tables of the store.

Values and statuses come from the code that produces them today, not from copies of its rules:
  sig         routes_common.signature for a point inside the basin, with the elevation call switched off
              (elev_point and the two relief values depend on the point and are stored as null)
  row_status  engine._areal_signature_from_basin_set, with attach_values (values and global ranks) run once for all basins
              and sliced per basin

  neighbours, flow, eco_shares   the functions the route calls today, one basin at a time; `ord` keeps their order
  river_lengths   per river class (ord_flow), the longest length of one reach inside the basin; the cutoff
                  (wo07_rivers.OWN_MIN_KM) is applied when read: min(ord_flow) WHERE max_km > cutoff is OWN_SQL's answer

Usage: python -m scripts.edop.whgmodal.whgm_wo04_build_store [--level 6] [--table NAME ...] [--trial N]
No --table builds every table. --trial N builds N basins only (the WO-01 sample first); it replaces the level's rows.
"""
import argparse
import json
import subprocess
import time

import pandas as pd
from fastapi.encoders import jsonable_encoder

from app.db import signature as S
from scripts.edop.areas import engine as E
from scripts.edop.whg import wo07_classes, wo08_units
from scripts.edop.whgmodal import flow_now, ring_now
from scripts.shared.db_utils import db_connect
from scripts.edop.whg import level as L

POINT_ONLY = ('elev_point', 'relief_range_m', 'relief_position')
POINTS_CSV = 'output/edop/whgmodal/wo04/points.csv'
SCHEMA = 'profile'      # the tests build into a schema of their own

DDL = """
CREATE SCHEMA IF NOT EXISTS profile;
CREATE TABLE IF NOT EXISTS profile.basin_facts (
  level smallint, hybas_id bigint,
  sig json, row_status json, land_cover_name text, ring json,
  sub_area float8, up_area float8, lake_pct float8, glc_shares json, zone_code int, zone_name text, coast_outline_km float8,
  PRIMARY KEY (level, hybas_id));
CREATE TABLE IF NOT EXISTS profile.neighbours (
  level smallint, hybas_id bigint, ord smallint, nb_id bigint, shared_km float8, nb_area_km2 float8,
  PRIMARY KEY (level, hybas_id, ord));
CREATE TABLE IF NOT EXISTS profile.flow (
  level smallint, hybas_id bigint, nb_id bigint, flow_class text,
  PRIMARY KEY (level, hybas_id, nb_id));
CREATE TABLE IF NOT EXISTS profile.eco_shares (
  level smallint, hybas_id bigint, ord smallint, eco_id bigint, eco_name text, share float8,
  PRIMARY KEY (level, hybas_id, ord));
CREATE TABLE IF NOT EXISTS profile.river_lengths (
  level smallint, hybas_id bigint, ord_flow smallint, max_km float8,
  PRIMARY KEY (level, hybas_id, ord_flow));
CREATE TABLE IF NOT EXISTS profile.point_elevation (   -- a cache the app fills (app/db/signature.py); never rebuilt or emptied
  lat numeric(8,5), lon numeric(8,5), elev float8, source text, dataset text, resolution_m int,
  fetched_at timestamptz DEFAULT now(), PRIMARY KEY (lat, lon));
CREATE TABLE IF NOT EXISTS profile.build (
  table_name text, level smallint, built_at timestamptz, n_rows int, code_commit text, sources text,
  PRIMARY KEY (table_name, level));
"""


def plain(x):
    return json.loads(json.dumps(jsonable_encoder(x)))


def stored_signature(lat, lon, level):
    """signature_bands as the route returns them, with the point-only values emptied."""
    from app.api import routes_common
    keep = S.get_elevation_point
    S.get_elevation_point = lambda lat, lon: {'elev_point': None}
    try:
        pub = plain(routes_common.signature(lat=lat, lon=lon, bands='ABCDE', level=level, from_year=None, to_year=None, flat=False,
                                            place_links=None, scope='basin', radius_km=None, geom_wkt=None, detail=False))
    finally:
        S.get_elevation_point = keep
    bands = pub['signature_bands']
    for band in bands.values():
        for item in band['items']:
            if item['key'] in POINT_ONLY:
                item['value'] = None
    return bands


class EngineRows:
    """The engine's single-basin rows for many basins: values and ranks loaded once."""

    def __init__(self, conn, level, ids):
        self.conn, self.level = conn, level
        E._CATALOG_CACHE.setdefault(level, E.load_catalog(level=level))
        basins = pd.DataFrame(dict(hybas_id=pd.array(ids, dtype='int64'), weight=1.0))
        self.frames = E.attach_values(basins, E._CATALOG_CACHE[level], conn, E._LEVEL_TABLE[level], E._LEVEL_VIEW[level])

    def rows(self, hid):
        keep = E.attach_values
        E.attach_values = lambda *a, **k: tuple(f.loc[[hid]].copy() for f in self.frames)
        try:
            out = E._areal_signature_from_basin_set(
                pd.DataFrame(dict(hybas_id=[hid], weight=[1.0])), self.level, self.conn,
                scope=dict(type='single_basin', hybas_id=hid, level=self.level, n_units=1), shortfall=0.0, bands=list('ABCDE'))
        finally:
            E.attach_values = keep
        return plain(out['rows'])


def ring_values(conn, hid):
    """{variable: value or null} for the basin itself: what a neighbour comparison reads of it."""
    d = ring_now.ring_rows(conn, hid, nbs=[])
    return {v: (None if s != 'ok' else float(x)) for v, x, s in zip(d['variable'], d['value'], d['status'])}


def facts_row(conn, level, hid, lat, lon, engine_rows):
    rows = engine_rows.rows(hid)
    lc = next((r['representative_raw'] for r in rows if r['variable'] == 'land_cover_name'), None)
    sub, up = conn.execute(L.q('SELECT sub_area::float8, up_area::float8 FROM public.basin06 WHERE hybas_id = %s'), (hid,)).fetchone()
    code, name = wo07_classes.zone(conn, hid)
    return (level, hid, json.dumps(stored_signature(lat, lon, level)), json.dumps([[r['variable'], r['status']] for r in rows]), lc,
            json.dumps(ring_values(conn, hid)), sub, up, wo08_units.lake_pct(conn, hid), json.dumps(wo07_classes.glc_shares(conn, hid)),
            code, name, wo08_units.basin_coast(conn, hid, lat, lon)[0])


def basin_points(conn, trial):
    """[(hybas_id, lat, lon)] with a point inside each basin; a trial takes the WO-01 sample first, then by md5 of the id."""
    d = pd.DataFrame(conn.execute(L.q('SELECT hybas_id, ST_Y(ST_PointOnSurface(geom)), ST_X(ST_PointOnSurface(geom)), md5(hybas_id::text) '
                                  'FROM public.basin06')).fetchall(), columns=['hid', 'lat', 'lon', 'md5'])
    if trial:
        p = pd.read_csv(POINTS_CSV, dtype={'label': str})
        first = [int(x) for x in p['label'] if x.isdigit()]
        named = p[~p['label'].str.isdigit()]          # the slow river cases (Cusco, Iquitos)
        first += [int(r[0]) for q in named.itertuples() for r in conn.execute(
            L.q('SELECT hybas_id FROM public.basin06 WHERE ST_Intersects(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) LIMIT 1'),
            (q.lon, q.lat)).fetchall()]
        d['first'] = ~d['hid'].isin(first)
        d = d.sort_values(['first', 'md5']).head(trial)
    return [(int(h), float(a), float(o)) for h, a, o in zip(d['hid'], d['lat'], d['lon'])]


def stamp(conn, table, level, n_rows, sources):
    commit = subprocess.run(['git', 'log', '-1', '--format=%h', '--', 'scripts', 'app'], capture_output=True, text=True).stdout.strip()
    conn.execute(f'INSERT INTO {SCHEMA}.build VALUES (%s,%s,now(),%s,%s,%s) ON CONFLICT (table_name, level) DO UPDATE '
                 'SET built_at = now(), n_rows = excluded.n_rows, code_commit = excluded.code_commit, sources = excluded.sources',
                 (table, level, n_rows, commit, sources.replace('basin06', f'basin0{level}')))
    conn.commit()


def size_of(conn, table):
    return conn.execute('SELECT pg_size_pretty(pg_total_relation_size(%s))', (f'{SCHEMA}.{table}',)).fetchone()[0]


def neighbour_rows(conn, level, hid):
    return [(level, hid, i, nb, km, area) for i, (nb, area, km) in enumerate(ring_now.neighbours(conn, hid))]


def flow_rows(conn, level, hid):
    nbs = [r[0] for r in conn.execute(f'SELECT nb_id FROM {SCHEMA}.neighbours WHERE level = %s AND hybas_id = %s ORDER BY ord',
                                      (level, hid)).fetchall()]
    return [(level, hid, int(nb), c) for nb, c in flow_now.flow(conn, hid, nbs).items()]


def eco_rows(conn, level, hid):
    return [(level, hid, i, e, name, share) for i, (e, name, share) in enumerate(wo08_units.eco_shares(conn, hid))]


RIVER_SQL = """
SELECT r.ord_flow::int, max(ST_Length(ST_Intersection(r.geom, b.geom)::geography) / 1000.0)::float8
FROM gaz.rivers r JOIN public.basin06 b ON ST_Intersects(r.geom, b.geom)
WHERE b.hybas_id = %s GROUP BY r.ord_flow ORDER BY r.ord_flow
"""


def river_rows(conn, level, hid):
    return [(level, hid, c, km) for c, km in conn.execute(L.q(RIVER_SQL), (hid,)).fetchall()]


SIMPLE = {'neighbours': (neighbour_rows, 6, 'BasinATLAS v1.0 (basin06)'),
          'flow': (flow_rows, 4, 'BasinATLAS v1.0 (next_down); reads profile.neighbours'),
          'eco_shares': (eco_rows, 6, 'RESOLVE Ecoregions 2017 (geom_valid); BasinATLAS v1.0 (basin06)'),
          'river_lengths': (river_rows, 4, 'HydroRIVERS v1.0 (gaz.rivers); BasinATLAS v1.0 (basin06)')}
TABLES = ['basin_facts', *SIMPLE]


def build_simple(conn, table, level, points):
    """One of the per-basin list tables, replaced for the level."""
    make, n_cols, sources = SIMPLE[table]
    t0 = time.perf_counter()
    conn.execute(f'DELETE FROM {SCHEMA}.{table} WHERE level = %s', (level,))
    n, failed = 0, []
    for i, (hid, _, _) in enumerate(points, 1):
        try:
            with conn.transaction(), conn.cursor() as cur:
                rows = make(conn, level, hid)
                cur.executemany(f'INSERT INTO {SCHEMA}.{table} VALUES ({",".join(["%s"] * n_cols)})', rows)
            n += len(rows)
        except Exception as e:
            failed.append((hid, f'{type(e).__name__}: {e}'[:200]))
        if i % 4000 == 0:
            print(f'  {table}: {i} of {len(points)} | {time.perf_counter() - t0:.0f}s | failed {len(failed)}', flush=True)
    stamp(conn, table, level, n, sources)
    print(f'{table}: {n} rows, {len(failed)} failed | total {time.perf_counter() - t0:.1f}s | size {size_of(conn, table)}', flush=True)
    for f in failed[:10]:
        print('  failed', *f)
    return failed


def build(conn, level=6, tables=TABLES, trial=None):
    with L.at(level):          # every lookup reused here reads the level's own basin table
        _build(conn, level, tables, trial)


def _build(conn, level, tables, trial):
    conn.execute(DDL.replace('profile.', f'{SCHEMA}.').replace('EXISTS profile;', f'EXISTS {SCHEMA};'))
    conn.commit()
    for table in [t for t in TABLES if t in tables]:       # neighbours before flow
        if table == 'basin_facts':
            build_basin_facts(conn, level, trial)
        else:
            build_simple(conn, table, level, basin_points(conn, trial))


def build_basin_facts(conn, level=6, trial=None):
    points = basin_points(conn, trial)
    t0 = time.perf_counter()
    engine_rows = EngineRows(conn, level, [h for h, _, _ in points])
    t_load = time.perf_counter() - t0
    conn.execute(f'DELETE FROM {SCHEMA}.basin_facts WHERE level = %s', (level,))
    failed = []
    for i, (hid, lat, lon) in enumerate(points, 1):
        try:
            with conn.transaction():
                conn.execute(f'INSERT INTO {SCHEMA}.basin_facts VALUES ({",".join(["%s"] * 13)})',
                             facts_row(conn, level, hid, lat, lon, engine_rows))
        except Exception as e:
            failed.append((hid, f'{type(e).__name__}: {e}'[:200]))
        if i % 1000 == 0:
            print(f'  {i} of {len(points)} | {time.perf_counter() - t0:.0f}s | failed {len(failed)}', flush=True)
    stamp(conn, 'basin_facts', level, len(points) - len(failed), 'BasinATLAS v1.0 (basin06); Natural Earth 10m coastline')
    print(f'basin_facts: {len(points) - len(failed)} rows, {len(failed)} failed | load and rank {t_load:.1f}s | '
          f'total {time.perf_counter() - t0:.1f}s | size {size_of(conn, "basin_facts")}')
    for f in failed[:10]:
        print('  failed', *f)
    return points, failed


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--level', type=int, default=6)
    ap.add_argument('--trial', type=int)
    ap.add_argument('--table', action='append', choices=TABLES)
    a = ap.parse_args()
    with db_connect() as conn:
        build(conn, a.level, a.table or TABLES, a.trial)
