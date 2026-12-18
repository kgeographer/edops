"""whgm WO-01, item 2b: the ring rows the WO-06 rules read, built at request time from the database instead of the saved
wo06_ring_values.csv (which exists for about 310 test basins and was made with one /api/areas basin_ring call per basin).

Members are the engine's own ring (resolve_basin_ring: ST_Touches on public.basin06, shared border in km rounded to 0.01).
Values are each member's own stored values: v_basin06_persist_rev2 (the source of the engine's single-basin raw values,
missing where the basin06 column holds -9999, as the engine decides), plus ele_mt_sav and for_pc_sse from basin06 as fetch_ring_rows takes them. Status is 'ok' or
'no_data'; the engine's 'outside_active_domain' for one basin means a zero-aware variable at 0, which the rules read as its
value, so the numbers the rules use are the same. Checked against the saved table: whgm_wo01_ring_compare.py.
"""
import pandas as pd

from scripts.edop.whg import missing
from scripts.edop.whg import wo06_rings as R
from scripts.edop.whg import level as L

VARS = sorted({v for v in R.MEAS.values() if v not in ('elev_mean', 'forest_extent', 'relief')} | {'elev_min', 'elev_max'})

RING_SQL = """
WITH c AS (SELECT geom FROM public.basin06 WHERE hybas_id = %s)
SELECT b.hybas_id, b.sub_area::float8,
       CASE WHEN ST_Dimension(ST_Intersection(b.geom, c.geom)) = 1
            THEN ROUND((ST_Length(ST_Intersection(b.geom, c.geom)::geography) / 1000.0)::numeric, 2)::float8
            ELSE 0.0 END AS shared_km
FROM public.basin06 b, c
WHERE ST_Touches(b.geom, c.geom)"""


_COLS = {}


def _db_cols():
    """{api key: basin06 column} from the engine's catalog; a value is missing where that column holds the source's -9999,
    as the engine decides (the view scales some columns, so slope's marker reads -999.9 there)."""
    n = L.get()
    if n not in _COLS:
        from scripts.edop.areas import engine as E
        _COLS[n] = E.load_catalog(n)['db_col'].to_dict()
    return _COLS[n]


def neighbours(conn, hid):
    """[(hybas_id, sub_area_km2, shared_km)] of every basin that touches `hid` (point contacts have shared_km 0)."""
    return [(int(h), float(a), float(s)) for h, a, s in conn.execute(L.q(RING_SQL), (int(hid),)).fetchall()]


def ring_rows(conn, hid, nbs=None):
    """The long rows (core, member, role, shared_km, area_km2, variable, value, status) for one basin and its ring."""
    hid = int(hid)
    nbs = neighbours(conn, hid) if nbs is None else nbs
    ids = [hid] + [n[0] for n in nbs]
    vals = {int(r[0]): dict(zip(VARS, r[1:])) for r in conn.execute(
        L.q(f'SELECT hybas_id, {", ".join(VARS)} FROM public.v_basin06_persist_rev2 WHERE hybas_id = ANY(%s)'), (ids,)).fetchall()}
    cols = _db_cols()
    marker = {int(r[0]): {v for v, x in zip(VARS, r[1:]) if x is None or x == missing.NODATA} for r in conn.execute(
        L.q(f'SELECT hybas_id, {", ".join(cols[v] for v in VARS)} FROM public.basin06 WHERE hybas_id = ANY(%s)'), (ids,)).fetchall()}
    ex = {int(h): (e, f, a) for h, e, f, a in conn.execute(
        L.q('SELECT hybas_id, ele_mt_sav, for_pc_sse, sub_area::float8 FROM public.basin06 WHERE hybas_id = ANY(%s)'), (ids,)).fetchall()}
    members = [(hid, 'core', None, ex[hid][2])] + [(h, 'neighbour', s, a) for h, a, s in nbs]
    out = []
    for m, role, shared, area in members:
        base = dict(core=hid, member=m, role=role, shared_km=shared, area_km2=area)
        for var in VARS:
            v = vals[m][var]
            gone = var in marker[m] or v is None
            out.append({**base, 'variable': var, 'value': None if gone else float(v), 'status': 'no_data' if gone else 'ok'})
        e, f, _ = ex[m]
        for var, v in (('elev_mean', e), ('forest_extent', f)):
            good = not missing.is_missing(v)
            out.append({**base, 'variable': var, 'value': float(v) if good else None, 'status': 'ok' if good else 'no_data'})
    return pd.DataFrame(out)
