"""whgm WO-02: a profile for any point on land, generated at request time.

No saved tables and no call to the local app: the signature and the single-basin values are fetched in-process (the route
functions themselves, so their output is what the HTTP calls gave), the neighbours, ring values and flow are built from the
database (scripts/edop/whgmodal/ring_now.py, flow_now.py), and the generator (wo04_fill, wo10_profiles) runs unchanged. River
sentences come from the tracked stopgap rows of the ten sample places (wo07_rivers.sample_table); other places have none.

A Level 08 request gets the profile of its Level 06 parent basin (an interim arrangement). A point within SNAP_M of a basin is
moved to it and the response says so (`point_moved`); a point farther from every basin raises NoBasinsError (a 404 with a reason).
"""
import json
import time

import pandas as pd
from fastapi.encoders import jsonable_encoder

from scripts.edop.areas.engine import NoBasinsError, resolve_point
from scripts.edop.whg import wo04_fill as W
from scripts.edop.whg import wo07_rivers as RV
from scripts.edop.whg import wo10_profiles as P
from scripts.edop.whgmodal import flow_now, ring_now

NAME_PLACEHOLDER = '[place name]'   # only if a {name} slot has no name-free variant in the template (v24 has one for each such line)
NEIGHBOUR_UNITS = {'S2.3', 'S5.2', 'S6.2', 'S6.3', 'S6.5', 'S6.ring'}   # units drawn from the basins that touch the basin


def _plain(x):
    """What the HTTP call would have returned: JSON types only."""
    return json.loads(json.dumps(jsonable_encoder(x)))


def fetch_in_process(lat, lon):
    """(signature, single-basin areas payload) at Level 06, bands A-E, as /api/signature and /api/areas return them;
    (None, None) where no basin is near (the generator's own convention for a 404)."""
    from app.api import routes_common, routes_sandbox
    try:
        pub = routes_common.signature(lat=lat, lon=lon, bands='ABCDE', level=6, from_year=None, to_year=None, flat=False,
                                      place_links=None, scope='basin', radius_km=None, geom_wkt=None, detail=False)
        ar = routes_sandbox.areas(scope='single_basin', lat=lat, lon=lon, radius_km=None, polity=None, year=None, level=6,
                                  bands='ABCDE', from_year=None, to_year=None, detail=False, skip_hyde_distribution=False,
                                  members_only=False, place_links=None)
    except NoBasinsError:
        return None, None
    return _plain(pub), _plain(ar)


def request_tables(conn, hid, rivers=None):
    """The generator's pairs, flow and ring inputs for one Level 06 basin, built now: (pairs, flow, ring, rivers)."""
    hid = int(hid)
    nbs = ring_now.neighbours(conn, hid)
    pairs = pd.DataFrame([dict(core_id=hid, nb_id=h, shared_km=s) for h, _, s in nbs], columns=['core_id', 'nb_id', 'shared_km'])
    fl = flow_now.flow(conn, hid, [h for h, _, _ in nbs])
    flow = pd.DataFrame([dict(core_id=hid, nb_id=h, flow_real=c) for h, c in fl.items()], columns=['core_id', 'nb_id', 'flow_real'])
    return pairs, flow, {hid: ring_now.ring_rows(conn, hid, nbs)}, rivers


def build_profile(conn, lat, lon, level=6, name=None):
    """(record, moved): the stored-record shape of wo10_profiles.build_record, and the `point_moved` dict or None.
    Raises NoBasinsError where no basin of that level lies within SNAP_M of the point."""
    rl, ro, moved = resolve_point(lat, lon, level, conn)
    # the Level 06 basin the profile is for (the point itself at Level 06; the parent of the resolved point at Level 08)
    pl, po = (lat, lon) if level == 6 else (rl, ro)
    l6 = resolve_point(pl, po, 6, conn)
    row = conn.execute('SELECT hybas_id FROM public.basin06 WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) LIMIT 1',
                       (l6[1], l6[0])).fetchone()
    pairs, flow, ring, rivers = request_tables(conn, row[0], RV.sample_table())
    F = W.build_facts(pl, po, conn, pairs, flow, ring=ring, rivers=rivers, fetch=fetch_in_process)
    if level == 8 and moved:
        F['snap_m'] = moved['distance_m']
    generated = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    with W.nameless(name is None):          # no name: the template's name-free lines (v24) are used where it has them
        U = W.fill_units(F)
        rec = P.build_record(name or NAME_PLACEHOLDER, F, U, generated)
    return rec, moved


def to_route_response(rec, level, moved, name, explain=False):
    """The lean response (wo10_profiles.to_response) plus what a caller of the route needs: the level served, the point's
    move, each unit with the scope it speaks for, and (explain) the generator's working."""
    out = P.to_response(rec)
    out.update(place=name, name_given=bool(name), level_requested=level, level_served=6)
    if level == 8:
        out['level_note'] = 'Level 8 request: this is the profile of the Level 6 parent basin (hybas_id), an interim arrangement.'
    if moved:
        out['point_moved'] = moved
    out['units'] = [dict(id=uid, scope='neighbours' if uid in NEIGHBOUR_UNITS else u['scope'], text=u['text'])
                    for uid, u in rec['units'].items() if u['ok'] and u['text']]
    if explain:
        out['explain'] = dict(provenance=rec['provenance'], notes=rec['notes'],
                              template={s['id']: s['template'] for s in rec['sections']},
                              units=rec['units'])
    return out
