"""whgm WO-02: a profile for any point on land, generated at request time.

WO-04: the basin's facts are read from the profile store (scripts/edop/whgmodal/store_now.py) where the basin is there. The
rest of this note describes the live path, used for a basin that is not in the store (`store_fallback` is then true).

No call to the local app: the signature and the single-basin values are fetched in-process (the route
functions themselves, so their output is what the HTTP calls gave), the neighbours, ring values and flow are built from the
database (scripts/edop/whgmodal/ring_now.py, flow_now.py), and the generator (wo04_fill, wo10_profiles) runs unchanged. River
sentences (S3.1, S3.3) come from a lookup made now for the resolved point (wo07_rivers.point_row); the setting
EDOPS_PROFILE_RIVERS ("off") switches them off. With no `name` the template's name-free lines are used.

A Level 08 request gets the profile of its Level 06 parent basin (an interim arrangement). A point within SNAP_M of a basin is
moved to it and the response says so (`point_moved`); a point farther from every basin raises NoBasinsError (a 404 with a reason).
"""
import json
import logging
import time

import pandas as pd
import psycopg
from fastapi.encoders import jsonable_encoder

from scripts.edop.areas import source_registry
from scripts.edop.areas.engine import NoBasinsError, resolve_point
from scripts.edop.whg import wo04_fill as W
from scripts.edop.whg import wo07_rivers as RV
from scripts.edop.whg import wo10_profiles as P
from scripts.edop.whg import level as L
from scripts.edop.whgmodal import flow_now, ring_now, store_now

log = logging.getLogger(__name__)


class _Deadline:
    """The connection as the river lookup sees it: one time limit for all its statements together. Each statement gets what is
    left as its statement_timeout (local to the transaction)."""

    def __init__(self, conn, limit_ms):
        self.conn, self.end = conn, time.monotonic() + limit_ms / 1000.0

    def execute(self, sql, params=None):
        left = int((self.end - time.monotonic()) * 1000)
        if left < 1:
            raise psycopg.errors.QueryCanceled('river lookup time limit reached')
        self.conn.execute("SELECT set_config('statement_timeout', %s, true)", (str(left),))
        return self.conn.execute(sql, params)


class _LiveRivers:
    """What build_facts takes as `rivers`: the river row of one point, looked up now. A lookup that fails (a missing table) or
    passes its time limit is logged and gives no row, so the profile still comes back, without river sentences."""

    def __init__(self, conn, lat, lon, own=None):
        self.conn, self.lat, self.lon, self.own = conn, lat, lon, own
        self.timed_out = False

    def get(self, _key):
        from app.settings import settings
        limit = settings.EDOPS_PROFILE_RIVERS_TIMEOUT_MS
        deadline = _Deadline(self.conn, limit)
        try:
            before = self.conn.execute("SELECT current_setting('statement_timeout')").fetchone()[0]
            row = RV.point_row(deadline, self.lat, self.lon, **({'own': self.own} if self.own else {}))
            self.conn.execute("SELECT set_config('statement_timeout', %s, true)", (before,))
            return row
        except Exception as e:
            # a cancel inside a GEOS calculation raises InternalError, not QueryCanceled, so the clock decides too
            # (5 ms of grace: statement_timeout is set in whole milliseconds and can fire just before the deadline)
            if isinstance(e, psycopg.errors.QueryCanceled) or time.monotonic() >= deadline.end - 0.005:
                self.timed_out = True
                log.warning('river lookup passed %s ms at %s,%s; the profile has no river sentences', limit, self.lat, self.lon)
            else:
                log.exception('river lookup failed at %s,%s; the profile has no river sentences', self.lat, self.lon)
            self.conn.rollback()        # also undoes the local statement_timeout
            return None


NAME_PLACEHOLDER = '[place name]'   # only if a {name} slot has no name-free variant in the template (v24 has one for each such line)
NEIGHBOUR_UNITS = {'S2.3', 'S5.2', 'S6.2', 'S6.3', 'S6.5', 'S6.ring'}   # units drawn from the basins that touch the basin
UNIT_SCOPES = {**dict.fromkeys(NEIGHBOUR_UNITS, 'neighbours'), 'S1.2c': 'basin', 'S8.osm': 'note'}   # where the response differs from the record
SECTION_SCOPES = {'S1': 'point', 'S2': 'basin', 'S3': 'basin', 'S4': 'basin', 'S5': 'basin', 'S6': 'neighbours', 'S7': 'basin', 'S8': 'note'}
GENERATED_BY = 'edops-rules'
CITATION = ('EDOPS: Environmental Dimensions of Place Service, {label} ({year}). Computing Place. {url}. '
            'Environmental profile generated {date}, templates v{version}.')


def _plain(x):
    """What the HTTP call would have returned: JSON types only."""
    return json.loads(json.dumps(jsonable_encoder(x)))


def fetch_in_process(lat, lon):
    """(signature, single-basin areas payload) at the current level (6 unless set), bands A-E, as /api/signature and /api/areas return them;
    (None, None) where no basin is near (the generator's own convention for a 404)."""
    from app.api import routes_common, routes_sandbox
    try:
        pub = routes_common.signature(lat=lat, lon=lon, bands='ABCDE', level=L.get(), from_year=None, to_year=None, flat=False,
                                      place_links=None, scope='basin', radius_km=None, geom_wkt=None, detail=False)
        ar = routes_sandbox.areas(scope='single_basin', lat=lat, lon=lon, radius_km=None, polity=None, year=None, level=L.get(),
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


def build_profile(conn, lat, lon, level=6, name=None, profile_level=6):
    """(record, moved): the stored-record shape of wo10_profiles.build_record, and the `point_moved` dict or None.
    Raises NoBasinsError where no basin of that level lies within SNAP_M of the point. `level` is the level requested
    (Level 8 is served from its Level 6 parent); `profile_level` is the level of the basin profiled, 8 only for the
    whgm WO-07 trial, never set by the route."""
    if profile_level != 6:
        with L.at(profile_level):
            return _build_profile(conn, lat, lon, profile_level, name)
    return _build_profile(conn, lat, lon, level, name)


def _build_profile(conn, lat, lon, level, name):
    rl, ro, moved = resolve_point(lat, lon, level, conn)
    # the basin the profile is for: the point's own at the profiled level; at Level 6, a Level 8 request uses the parent
    pl, po = (lat, lon) if level == L.get() else (rl, ro)
    l6 = resolve_point(pl, po, L.get(), conn)
    row = conn.execute(L.q('SELECT hybas_id FROM public.basin06 WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) LIMIT 1'),
                       (l6[1], l6[0])).fetchone()
    from app.settings import settings
    stored = store_now.load(conn, row[0]) if settings.EDOPS_PROFILE_STORE else None
    if stored:
        pairs, flow, ring = store_now.request_tables(stored)
        fetch, basin = store_now.fetch(stored, *l6), store_now.basin_lookups(stored)
    else:
        pairs, flow, ring, _ = request_tables(conn, row[0])
        fetch, basin = fetch_in_process, None
    own = store_now.own_river_order if stored else None
    rivers = _LiveRivers(conn, rl, ro, own) if settings.EDOPS_PROFILE_RIVERS else None
    F = W.build_facts(pl, po, conn, pairs, flow, ring=ring, rivers=rivers, fetch=fetch, basin=basin)
    if level == 8 and moved:
        F['snap_m'] = moved['distance_m']
    generated = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    with W.nameless(name is None):          # no name: the template's name-free lines (v24) are used where it has them
        U = W.fill_units(F)
        rec = P.build_record(name or NAME_PLACEHOLDER, F, U, generated)
    rec['elev_source'] = (F.get('pub') or {}).get('elev_source')     # which elevation service answered, for `sources`
    rec['rivers_timed_out'] = bool(rivers and rivers.timed_out)      # for `sources`, and the response's cache lifetime
    rec['store_fallback'] = not stored                              # computed live (not in the store, or the store switched off)
    rec['store_built'] = stored['built'] if stored else None         # so that an old store shows
    return rec, moved


ELEVATION_IDS = {'opentopodata': 'opentopodata_mapzen', 'open-meteo': 'open_meteo_elevation'}   # as /api/signature credits them


def sources_for(rec, links):
    """The profile's `sources` block: each source that contributed to this response (registry ids), BasinATLAS always."""
    ok = lambda *uids: any(rec['units'].get(u, {}).get('ok') for u in uids)
    named = ok('S8.osm')                                     # a river name is shown
    used = ['basinatlas_v1']
    elevation = ELEVATION_IDS.get(rec.get('elev_source'))
    if elevation:
        used.append(elevation)
    for source_id, contributed in (('resolve_ecoregions_2017', ok('S1.2a', 'S1.4')),
                                   ('hydrorivers_v1', ok('S3.1', 'S3.3')),
                                   ('natural_earth_10m', named or ok('S7.2', 'S7.3')),
                                   ('openstreetmap', named),
                                   ('wikidata', named),
                                   ('oneearth', bool(links.get('ecoregions'))),
                                   ('wikipedia', bool(links.get('wikipedia')))):
        if contributed:
            used.append(source_id)
    notes = {i: 'linked only' for i in ('oneearth', 'wikipedia') if i in used}
    late = [source_registry.Decision('hydrorivers_v1', False, 'timeout')] if rec.get('rivers_timed_out') else []
    return source_registry.sources_block(decisions=late, used=used, notes=notes)


def to_route_response(rec, level, moved, name, explain=False):
    """The lean response (wo10_profiles.to_response) plus what a caller of the route needs: the level served, the point's
    move, each section's scope, the generated-text labels, and (explain) the units and the generator's working."""
    from app.settings import settings
    out = P.to_response(rec, settings.EDOPS_PUBLIC_URL)
    out.update(place=name, name_given=bool(name), level_requested=level, level_served=6, sources=sources_for(rec, out['links']))
    out['sections'] = [dict(s, scope=SECTION_SCOPES[s['id']]) for s in out['sections']]
    out.update(generated_text=True, generated_by=GENERATED_BY,
               citation=CITATION.format(label=settings.EDOPS_VERSION_LABEL, url=settings.EDOPS_PUBLIC_URL, year=rec['generated'][:4],
                                        date=rec['generated'][:10], version=rec['template_version']))
    if level == 8:
        out['level_note'] = 'Level 8 request: this is the profile of the Level 6 parent basin (hybas_id), an interim arrangement.'
    if moved:
        out['point_moved'] = moved
    out.update(store_fallback=rec['store_fallback'], store_built=rec['store_built'])
    if explain:
        units = {uid: dict(u, scope=UNIT_SCOPES.get(uid, u['scope'])) for uid, u in rec['units'].items()}   # one scope per unit in the response
        out['units'] = [dict(id=uid, scope=u['scope'], text=u['text'].replace('{name}', rec['place']))
                        for uid, u in units.items() if u['ok'] and u['text']]   # a unit that opens with the place keeps {name} until here
        out['explain'] = dict(provenance=rec['provenance'], notes=rec['notes'],
                              template={s['id']: s['template'] for s in rec['sections']},
                              units=units)
    return out
