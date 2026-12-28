"""whgm WO-04: build the profile store (schema `profile`). All tables of the store.

Values and statuses come from the code that produces them today, not from copies of its rules:
  sig         routes_common.signature for a point inside the basin, with the elevation call switched off
              (elev_point and the two relief values depend on the point and are stored as null)
  row_status  engine._areal_signature_from_basin_set, with attach_values (values and global ranks) run once for all basins
              and sliced per basin

  neighbours, flow, eco_shares   the functions the route calls today, one basin at a time; `ord` keeps their order
  river_lengths   per river class (ord_flow), the longest length of one reach inside the basin; the cutoff
                  (wo07_rivers.OWN_MIN_KM) is applied when read: min(ord_flow) WHERE max_km > cutoff is OWN_SQL's answer

Usage: python -m scripts.edop.whgmodal.whgm_wo04_build_store [--level 6] [--table NAME ...] [--trial N | --basins FILE]
       [--schema NAME] [--resume] [--limit N] [--log FILE]
No --table builds every table. --trial N builds N basins only (the WO-01 sample first); --basins FILE the ids listed.
A table is built in chunks of CHUNK basins, each committed with a record in `progress`: --resume carries on from there
(without it the level's rows are replaced); --limit N stops a table after N basins (to show the resume). --log writes
timings and the CPU and memory of this process and its database backend, sampled every few seconds (whgm WO-07).
"""
import argparse
import json
import subprocess
import threading
import time

import psutil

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
CREATE TABLE IF NOT EXISTS profile.progress (   -- basins done, per table and level: what --resume skips
  table_name text, level smallint, hybas_id bigint, PRIMARY KEY (table_name, level, hybas_id));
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
            item.pop('unit', None)                  # units come from the catalog at request time; not stored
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


BASINS = None       # --basins: the ids to build (in this order)


def basin_points(conn, trial):
    """[(hybas_id, lat, lon)] with a point inside each basin; a trial takes the WO-01 sample first, then by md5 of the id;
    with BASINS, exactly those basins."""
    if BASINS:
        got = {int(h): (float(a), float(o)) for h, a, o in conn.execute(L.q(
            'SELECT hybas_id::bigint, ST_Y(ST_PointOnSurface(geom)), ST_X(ST_PointOnSurface(geom)) FROM public.basin06 '
            'WHERE hybas_id = ANY(%s)'), (BASINS,)).fetchall()}
        missing_ids = [h for h in BASINS if h not in got]
        if missing_ids:
            raise SystemExit(f'not Level {L.get()} basins: {missing_ids[:5]}')
        return [(h, *got[h]) for h in BASINS]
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


CHUNK = 50          # basins per commit
RESUME, LIMIT = False, None


def todo(conn, table, level, points):
    """The points still to build: all (and the level's rows and progress cleared), or with RESUME those not recorded."""
    if RESUME:
        done = {r[0] for r in conn.execute(f'SELECT hybas_id FROM {SCHEMA}.progress WHERE table_name = %s AND level = %s',
                                           (table, level)).fetchall()}
        points = [p for p in points if p[0] not in done]
        print(f'{table}: resuming, {len(done)} done, {len(points)} to do', flush=True)
    else:
        conn.execute(f'DELETE FROM {SCHEMA}.{table} WHERE level = %s', (level,))
        conn.execute(f'DELETE FROM {SCHEMA}.progress WHERE table_name = %s AND level = %s', (table, level))
        conn.commit()
    return points[:LIMIT] if LIMIT else points


def chunks(conn, table, level, points, insert_rows):
    """Build points in chunks; each chunk's rows and its progress records are committed together. (n_rows, failed)."""
    n, failed, t0 = 0, [], time.perf_counter()
    for i in range(0, len(points), CHUNK):
        part = points[i:i + CHUNK]
        for hid, lat, lon in part:
            try:
                with conn.transaction():
                    n += insert_rows(hid, lat, lon)
            except Exception as e:
                failed.append((hid, f'{type(e).__name__}: {e}'[:200]))
        conn.cursor().executemany(f'INSERT INTO {SCHEMA}.progress VALUES (%s, %s, %s) ON CONFLICT DO NOTHING',
                                  [(table, level, h) for h, _, _ in part])
        conn.commit()
        if (i // CHUNK + 1) % 80 == 0:
            print(f'  {table}: {i + len(part)} of {len(points)} | {time.perf_counter() - t0:.0f}s | failed {len(failed)}', flush=True)
    return n, failed


def level_rows(conn, table, level):
    return conn.execute(f'SELECT count(*) FROM {SCHEMA}.{table} WHERE level = %s', (level,)).fetchone()[0]


def build_simple(conn, table, level, points):
    """One of the per-basin list tables, for the level (replaced, or resumed)."""
    make, n_cols, sources = SIMPLE[table]
    t0 = time.perf_counter()
    points = todo(conn, table, level, points)

    def insert(hid, lat, lon):
        rows = make(conn, level, hid)
        with conn.cursor() as cur:
            cur.executemany(f'INSERT INTO {SCHEMA}.{table} VALUES ({",".join(["%s"] * n_cols)})', rows)
        return len(rows)
    n, failed = chunks(conn, table, level, points, insert)
    stamp(conn, table, level, level_rows(conn, table, level), sources)
    PHASES.append(dict(table=table, basins=len(points), rows=n, failed=len(failed), seconds=time.perf_counter() - t0))
    print(f'{table}: {len(points)} basins, {n} rows, {len(failed)} failed | total {time.perf_counter() - t0:.1f}s | '
          f'size {size_of(conn, table)}', flush=True)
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
    points = todo(conn, 'basin_facts', level, points)
    engine_rows = EngineRows(conn, level, [h for h, _, _ in points])
    t_load = time.perf_counter() - t0
    PHASES.append(dict(table='basin_facts: load and rank', basins=len(points), seconds=t_load))

    def insert(hid, lat, lon):
        conn.execute(f'INSERT INTO {SCHEMA}.basin_facts VALUES ({",".join(["%s"] * 13)})', facts_row(conn, level, hid, lat, lon, engine_rows))
        return 1
    _, failed = chunks(conn, 'basin_facts', level, points, insert)
    stamp(conn, 'basin_facts', level, level_rows(conn, 'basin_facts', level), 'BasinATLAS v1.0 (basin06); Natural Earth 10m coastline')
    PHASES.append(dict(table='basin_facts: rows', basins=len(points), rows=len(points) - len(failed), failed=len(failed),
                       seconds=time.perf_counter() - t0 - t_load))
    print(f'basin_facts: {len(points) - len(failed)} rows, {len(failed)} failed | load and rank {t_load:.1f}s | '
          f'total {time.perf_counter() - t0:.1f}s | size {size_of(conn, "basin_facts")}')
    for f in failed[:10]:
        print('  failed', *f)
    return points, failed


PHASES = []          # per table: basins, rows, seconds (for --log)


class Sampler(threading.Thread):
    """CPU (% of one core) and resident memory of this process and of its database backend, every `every` seconds."""

    def __init__(self, backend_pid, every=2.0):
        super().__init__(daemon=True)
        self.procs = {'python': psutil.Process(), 'backend': psutil.Process(backend_pid)}
        self.every, self.samples, self.stop = every, [], threading.Event()
        for p in self.procs.values():
            p.cpu_percent(None)

    def run(self):
        while not self.stop.wait(self.every):
            row = dict(t=time.time(), phase=len(PHASES))
            for k, p in self.procs.items():
                with p.oneshot():
                    row[f'{k}_cpu'], row[f'{k}_rss_mb'] = p.cpu_percent(None), p.memory_info().rss / 2 ** 20
            self.samples.append(row)


def machine():
    vm = psutil.virtual_memory()
    return dict(cores=psutil.cpu_count(), cores_physical=psutil.cpu_count(logical=False), mem_gb=round(vm.total / 2 ** 30, 1),
                mem_available_gb=round(vm.available / 2 ** 30, 1), load_avg=[round(x, 2) for x in psutil.getloadavg()])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--level', type=int, default=6)
    ap.add_argument('--trial', type=int)
    ap.add_argument('--basins')
    ap.add_argument('--schema', default='profile')
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--limit', type=int)
    ap.add_argument('--log')
    ap.add_argument('--table', action='append', choices=TABLES)
    a = ap.parse_args()
    SCHEMA, RESUME, LIMIT = a.schema, a.resume, a.limit
    if a.basins:
        BASINS = [int(x) for x in open(a.basins).read().split()]
    with db_connect() as conn:
        sampler = Sampler(conn.info.backend_pid) if a.log else None   # the backend is local (same machine) in both places
        if sampler:
            sampler.start()
        t0, start = time.perf_counter(), machine()
        build(conn, a.level, a.table or TABLES, a.trial)
        if sampler:
            sampler.stop.set(); sampler.join()
            json.dump(dict(machine=start, level=a.level, schema=SCHEMA, resume=RESUME, limit=LIMIT, total_seconds=time.perf_counter() - t0,
                           phases=PHASES, samples=sampler.samples), open(a.log, 'w'), indent=1)
