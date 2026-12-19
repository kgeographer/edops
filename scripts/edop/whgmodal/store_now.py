"""whgm WO-04, item 3: what the profile generator needs for one basin, read from the store (schema `profile`).

The tables are built by whgm_wo04_build_store.py. Everything is returned in the shape the live code gives it, so the generator
and its rules do not change. Point facts are not stored: the elevation is looked up here, and the point's ecoregion, the river
reach distances and the coast distance from the point stay in the generator's own lookups. A basin that is not in the store
gives None, and the route computes the profile as it did before.
"""
import logging
from datetime import timezone

import pandas as pd
import psycopg

from app.db import signature as S
from scripts.edop.whg import wo07_rivers as RV
from scripts.edop.whg import level as L

log = logging.getLogger(__name__)

SCHEMA = 'profile'   # the store's schema; whgm WO-07 reads its trial schema
FACTS = ('sig', 'row_status', 'land_cover_name', 'ring', 'sub_area', 'up_area', 'lake_pct', 'glc_shares', 'zone_code',
         'zone_name', 'coast_outline_km')


def load(conn, hid):
    """Everything stored for one Level 06 basin, or None where the basin (or the store) is not there."""
    hid = int(hid)
    key = (L.get(), hid)
    try:
        row = conn.execute(f'SELECT {", ".join(FACTS)} FROM {SCHEMA}.basin_facts WHERE level = %s AND hybas_id = %s', key).fetchone()
        if row is None:
            return None
        b = dict(zip(FACTS, row), hybas_id=hid)
        b['neighbours'] = conn.execute(f'SELECT nb_id, nb_area_km2, shared_km FROM {SCHEMA}.neighbours WHERE level = %s AND hybas_id = %s '
                                       'ORDER BY ord', key).fetchall()
        b['flow'] = dict(conn.execute(f'SELECT nb_id, flow_class FROM {SCHEMA}.flow WHERE level = %s AND hybas_id = %s', key).fetchall())
        b['eco_shares'] = conn.execute(f'SELECT eco_id, eco_name, share FROM {SCHEMA}.eco_shares WHERE level = %s AND hybas_id = %s '
                                       'ORDER BY ord', key).fetchall()
        ids = [n[0] for n in b['neighbours']]
        rings = dict(conn.execute(f'SELECT hybas_id, ring FROM {SCHEMA}.basin_facts WHERE level = %s AND hybas_id = ANY(%s)',
                                  (L.get(), ids)).fetchall())
        if len(rings) != len(ids):
            log.warning('profile store: neighbours of basin %s are missing; computing live', hid)
            return None
        b['rings'] = {hid: b['ring'], **rings}
        built = conn.execute(f'SELECT min(built_at) FROM {SCHEMA}.build WHERE level = %s', (L.get(),)).fetchone()[0]
        b['built'] = None if built is None else built.astimezone(timezone.utc).date().isoformat()      # the oldest table's
        return b
    except (psycopg.errors.UndefinedTable, psycopg.errors.UndefinedColumn, psycopg.errors.InsufficientPrivilege):
        log.exception('profile store cannot be read; computing live')
        conn.rollback()
        return None


def request_tables(b):
    """(pairs, flow, ring) as profile_request.request_tables builds them."""
    hid = b['hybas_id']
    pairs = pd.DataFrame([dict(core_id=hid, nb_id=h, shared_km=s) for h, _, s in b['neighbours']],
                         columns=['core_id', 'nb_id', 'shared_km'])
    flow = pd.DataFrame([dict(core_id=hid, nb_id=h, flow_real=b['flow'][h]) for h, _, _ in b['neighbours'] if h in b['flow']],
                        columns=['core_id', 'nb_id', 'flow_real'])
    members = [(hid, 'core', None, b['sub_area'])] + [(h, 'neighbour', s, a) for h, a, s in b['neighbours']]
    rows = [dict(core=hid, member=m, role=role, shared_km=shared, area_km2=area, variable=var, value=v,
                 status='no_data' if v is None else 'ok')
            for m, role, shared, area in members for var, v in b['rings'][m].items()]
    return pairs, flow, {hid: pd.DataFrame(rows)}


def fetch(b, lat, lon, moved):
    """The generator's fetch hook: (signature, areas payload) holding what it reads of them. lat, lon and moved are the
    resolved point, as /api/signature resolves it; the elevation is looked up for that point."""
    def get(_lat, _lon):
        try:
            elev = S.get_elevation_point(lat=lat, lon=lon)
        except Exception as e:
            elev = dict(elev_point=None, elev_error=str(e))
        bands = {g: dict(band, items=[dict(i, value=elev.get('elev_point')) if i['key'] == 'elev_point' else i for i in band['items']])
                 for g, band in b['sig'].items()}
        pub = dict(elev, hybas_id=b['hybas_id'], signature_bands=bands)
        if moved:
            pub['point_moved'] = moved
        rows = [dict(variable=v, status=s) for v, s in b['row_status']]
        for r in rows:
            if r['variable'] == 'land_cover_name':
                r['representative_raw'] = b['land_cover_name']
        return pub, dict(scope=dict(hybas_id=b['hybas_id']), rows=rows)
    return get


def basin_lookups(b):
    """What build_facts takes as `basin`: the basin's own lookups."""
    return dict(sub_area=b['sub_area'], up_area=b['up_area'], lake_pct=b['lake_pct'], coast_outline_km=b['coast_outline_km'],
                glc=[tuple(x) for x in b['glc_shares']], zone=(b['zone_code'], b['zone_name']),
                eco_shares=[tuple(x) for x in b['eco_shares']])


def own_river_order(conn, hid):
    """The largest river class in a basin (wo07_rivers.OWN_SQL's answer) from the stored lengths; live for a basin not stored."""
    if conn.execute(f'SELECT 1 FROM {SCHEMA}.basin_facts WHERE level = %s AND hybas_id = %s', (L.get(), hid)).fetchone() is None:
        return RV.own_order(conn, hid)
    return conn.execute(f'SELECT min(ord_flow)::int FROM {SCHEMA}.river_lengths WHERE level = %s AND hybas_id = %s AND max_km > %s',
                        (L.get(), hid, RV.OWN_MIN_KM)).fetchone()[0]
