"""A WHG locus (several points for one place) for POST /api/profile (whgmodal WO-06).

The profile is of the basin holding the locus's medoid: of the distinct points, the one with the least total geodesic
distance (WGS84) to the others; ties go to the first in sorted order (lon, then lat).
"""
from pyproj import Geod

from scripts.edop.whg import level as L
from scripts.edop.whgmodal import store_now

_GEOD = Geod(ellps='WGS84')


def distinct_points(points):
    """The distinct (lon, lat) pairs, sorted by lon, then lat."""
    return sorted({(float(lon), float(lat)) for lon, lat in points})


def km(a, b):
    """Geodesic distance in km between two (lon, lat) points."""
    return _GEOD.inv(a[0], a[1], b[0], b[1])[2] / 1000.0


def medoid(pts):
    """The medoid of sorted distinct (lon, lat) points; the first in order wins a tie."""
    best, best_total = None, None
    for p in pts:
        total = sum(km(p, q) for q in pts)
        if best_total is None or total < best_total - 1e-9:
            best, best_total = p, total
    return best


MAX_KM = 5.0       # points farther than this from the medoid are set aside, not resolved
MAX_POINTS = 10    # at most this many points are used (the medoid among them), the nearest to the medoid


def select(points):
    """{'received', 'distinct', 'medoid', 'used', 'set_aside'}: the medoid and the points the profile uses, and the points
    set aside, each {'lon', 'lat', 'km', 'reason'}. 'used' is in order of distance from the medoid, the medoid first."""
    pts = distinct_points(points)
    md = medoid(pts)
    by_km = sorted(((km(md, p), p) for p in pts), key=lambda t: (t[0], t[1]))
    near = [t for t in by_km if t[0] <= MAX_KM]
    used, aside = near[:MAX_POINTS], []
    aside += [dict(lon=p[0], lat=p[1], km=round(d, 2), reason=f'over the {MAX_POINTS}-point limit') for d, p in near[MAX_POINTS:]]
    aside += [dict(lon=p[0], lat=p[1], km=round(d, 2), reason=f'over {MAX_KM:g} km from the medoid') for d, p in by_km if d > MAX_KM]
    return dict(received=len(points), distinct=len(pts), medoid=md,
                used=[dict(lon=p[0], lat=p[1], km=round(d, 2)) for d, p in used], set_aside=aside)




def _basin_of(conn, lon, lat):
    """(hybas_id, point_moved or None) of the basin at the current level for a point, as the routes resolve it; None if none within 5 km."""
    from scripts.edop.areas.engine import NoBasinsError, resolve_point
    try:
        rl, ro, moved = resolve_point(lat, lon, L.get(), conn)
    except NoBasinsError:
        return None, None
    row = conn.execute(L.q('SELECT hybas_id FROM public.basin06 WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) LIMIT 1'),
                       (ro, rl)).fetchone()
    return int(row[0]), moved


def relations(conn, hid, others):
    """{other: flow class} relative to basin `hid`: the store's flow rows at the current level as they are (same, up1, upN, dn1, dnN,
    other), 'none' for a basin not among them. Where the store has no rows for `hid`, the same classes are computed live."""
    rows = conn.execute(f'SELECT nb_id, flow_class FROM {store_now.SCHEMA}.flow WHERE level = %s AND hybas_id = %s',
                        (L.get(), int(hid))).fetchall()
    if rows:
        flow = {int(n): c for n, c in rows}
    else:
        from scripts.edop.whgmodal import flow_now, ring_now
        flow = flow_now.flow(conn, hid, [h for h, _, _ in ring_now.neighbours(conn, hid)])
    return {int(o): flow.get(int(o), 'none') for o in others}


def other_basins(conn, sel, medoid_hid, level=6):
    """Resolve the used points other than the medoid. Returns the other basins, [{'hybas_id', 'points', 'relation'}] in
    order of points (most first, then hybas_id); a point with no basin within 5 km moves from sel['used'] to
    sel['set_aside']; each used point gains 'hybas_id' (and 'point_moved' when moved). Points resolve at `level` (6 or 8)."""
    with L.at(level):
        return _other_basins(conn, sel, medoid_hid)


def _other_basins(conn, sel, medoid_hid):
    counts, kept = {}, []
    for i, p in enumerate(sel['used']):
        if i == 0:                                   # the medoid: its basin is the profile's
            kept.append(dict(p, hybas_id=int(medoid_hid)))
            continue
        hid, moved = _basin_of(conn, p['lon'], p['lat'])
        if hid is None:
            sel['set_aside'].append(dict(p, reason='no basin within 5 km'))
            continue
        kept.append(dict(p, hybas_id=hid, **({'point_moved': moved} if moved else {})))
        if hid != int(medoid_hid):
            counts[hid] = counts.get(hid, 0) + 1
    sel['used'] = kept
    rel = relations(conn, medoid_hid, counts)
    nd = dict(conn.execute(L.q('SELECT hybas_id::bigint, next_down::bigint FROM public.basin06 WHERE hybas_id = ANY(%s)'),
                           ([int(medoid_hid)] + [int(h) for h in counts],)).fetchall())
    return [dict(hybas_id=h, points=n, relation=rel[h],
                 same_next_basin=rel[h] == 'same' and nd.get(h) is not None and nd.get(h) == nd.get(int(medoid_hid)))
            for h, n in sorted(counts.items(), key=lambda t: (-t[1], t[0]))]


def _rel_key(o):
    """The template clause for an other basin: `same_next` for a `same` basin draining into the same next basin."""
    return 'same_next' if o['relation'] == 'same' and o.get('same_next_basin') else o['relation']


RELATIONS = ('dn1', 'dnN', 'up1', 'upN', 'same', 'same_next', 'other')
KEYS = ({'S8.point.locus', 'locus.one', 'locus.some', 'locus.only_nearby', 'locus.more_nearby', 'locus.nearby.one', 'locus.nearby.some',
         'locus.item'} | {f'locus.rel.{r}' for r in RELATIONS})   # profile_templates.md, part "A locus" (v26); optional


def sentence(name, others):
    """The Surroundings sentence for the other basins (profile_templates.md, "A locus"), or None when there are none."""
    from scripts.edop.whg import wo04_fill as W
    if not others:
        return None
    around = [o for o in others if o['relation'] != 'none']
    nearby = len(others) - len(around)
    near = (W.fmt('locus.nearby.one', {}) if nearby == 1 else W.fmt('locus.nearby.some', {'n': W.numword(nearby)})) if nearby else ''
    with W.nameless(name is None):
        vals = {'name': name}
        if len(around) == 1:
            out = W.fmt('locus.one', dict(vals, rel=W.fmt(f"locus.rel.{_rel_key(around[0])}", {})))
        elif around:
            items = [W.fmt('locus.item', {'rel': W.fmt(f"locus.rel.{_rel_key(o)}", {})}) for o in around]
            out = W.fmt('locus.some', dict(vals, n=W.numword(len(around)), list=', '.join(items[:-1]) + ', and ' + items[-1]))
        else:
            return W.fmt('locus.only_nearby', dict(vals, nearby=near))
    return out + (' ' + W.fmt('locus.more_nearby', {'nearby': near}) if nearby else '')


def _line(W, key, vals, parts=()):
    """A template line as explain records one: key (its `.noname` variant where used), raw text, the values of the slots
    the line has, parts."""
    key = W.resolve_key(key)
    raw = W.templates()['text'][key]
    return dict(key=key, raw=raw, vals={k: v for k, v in vals.items() if '{' + k + '}' in raw}, parts=list(parts))


def explained(name, others):
    """(text, unit, template line, note) for the locus sentence in the `explain` output, or None when there is none.
    The text is the same as sentence()'s; the line follows the shape of explain.template's lines."""
    from scripts.edop.whg import wo04_fill as W
    text = sentence(name, others)
    if text is None:
        return None
    around = [o for o in others if o['relation'] != 'none']
    nearby = len(others) - len(around)
    with W.nameless(name is None):
        txt = lambda key, vals=None: W.fmt(key, vals or {})
        rel = lambda o: _line(W, f'locus.rel.{_rel_key(o)}', {})
        if nearby:
            nk, nv = ('locus.nearby.one', {}) if nearby == 1 else ('locus.nearby.some', {'n': W.numword(nearby)})
            near_txt, near = txt(nk, nv), [_line(W, nk, nv)]
        else:
            near_txt, near = '', []
        if len(around) == 1:
            main = _line(W, 'locus.one', {'name': name, 'rel': txt(f'locus.rel.{_rel_key(around[0])}')}, [rel(around[0])])
        elif around:
            items = [txt('locus.item', {'rel': txt(f'locus.rel.{_rel_key(o)}')}) for o in around]
            main = _line(W, 'locus.some', {'name': name, 'n': W.numword(len(around)),
                                           'list': ', '.join(items[:-1]) + ', and ' + items[-1]},
                         [_line(W, 'locus.item', {'rel': txt(f'locus.rel.{_rel_key(o)}')}, [rel(o)]) for o in around])
        else:
            main = _line(W, 'locus.only_nearby', {'name': name, 'nearby': near_txt}, near)
        lines = [main] + ([_line(W, 'locus.more_nearby', {'nearby': near_txt}, near)] if nearby and around else [])
    unit = dict(scope='neighbours', ok=True, text=text, why=None, na=False, note=None, lines=lines)
    tpl = [dict(type='line', unit='S6.locus', **ln) for ln in lines]
    note = 'S6.locus: ' + '; '.join(f"{o['hybas_id']} ({o['relation']}{', same next basin' if o.get('same_next_basin') else ''}, "
                                    f"{o['points']} point{'s' if o['points'] != 1 else ''})" for o in others)
    return text, unit, tpl, note
