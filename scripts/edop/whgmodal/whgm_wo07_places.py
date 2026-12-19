"""whgm WO-07, item 4: the 30 places (approved by Karl 18 Dec) with their Level 6 and Level 8 basins.
Writes output/edop/whgmodal/wo07/places.csv: name, group, lat, lon, l6, l8, l8_moved_m, l6_area_km2, l8_area_km2."""
import json, os
import pandas as pd
from app.db.connection import db_connect
from scripts.edop.areas.engine import NoBasinsError, resolve_point
from scripts.edop.whg import locus

OUT = 'output/edop/whgmodal/wo07/places.csv'
SAMPLES = ['timbuktu', 'tbilisi', 'santa-fe', 'kaifeng', 'lviv', 'poltava', 'chaco-canyon', 'alexandria', 'utqiagvik']
GEONAMES = [3413829, 261745, 2523920, 2198148, 1280737]          # Reykjavík, Irákleion, Palermo (for Hilo: no basin), Suva, Lhasa


def places(conn):
    out = []
    for s in SAMPLES:
        r = json.load(open(f'app/static/profiles/{s}.json'))
        out.append((r['place'], 'sample', r['lat'], r['lon']))
    for l in json.load(open('docs/edop/_v1/whgmodal/whgm_wo05_loci_fixture.json'))['loci']:
        pts = locus.distinct_points([(m['lon'], m['lat']) for m in l['members']])
        lon, lat = locus.medoid(pts)
        out.append((l['title'].split(' (')[0], 'locus medoid', lat, lon))
    p = pd.read_csv('output/edop/whgmodal/wo04/points.csv', dtype={'label': str})
    out += [(r.label, 'slow river', r.lat, r.lon) for r in p[p.kind == 'slow_rivers'].itertuples()]
    out.append(('Pevensey (offshore)', 'moved point', 50.80, 0.37))
    for kind, n in (('coastal', 3), ('large', 2), ('other', 2)):
        out += [(None, f'random {kind} ({r.label})', r.lat, r.lon) for r in p[p.kind == kind].head(n).itertuples()]
    for g in GEONAMES:
        name, lat, lon = conn.execute('SELECT name, lat, lon FROM gaz.geonames_cities WHERE gnid = %s', (g,)).fetchone()
        out.append((name, f'geonames {g}', lat, lon))
    return out


def basin(conn, lat, lon, n):
    rl, ro, moved = resolve_point(lat, lon, n, conn)
    hid, area = conn.execute(f'SELECT hybas_id::bigint, sub_area::float8 FROM public.basin0{n} '
                             'WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) LIMIT 1', (ro, rl)).fetchone()
    return hid, area, (moved or {}).get('distance_m')


if __name__ == '__main__':
    conn = db_connect()
    rows = []
    for name, group, lat, lon in places(conn):
        try:
            h6, a6, _ = basin(conn, lat, lon, 6)
            h8, a8, m8 = basin(conn, lat, lon, 8)
        except NoBasinsError as e:
            print(f'no basin: {name or group}: {e.nearest_basin_km} km to the nearest'); continue
        rows.append(dict(name=name, group=group, lat=lat, lon=lon, l6=h6, l8=h8, l8_moved_m=m8, l6_area_km2=a6, l8_area_km2=a8))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    d = pd.DataFrame(rows); d.to_csv(OUT, index=False)
    print(d.to_string(index=False, float_format=lambda x: f'{x:.4g}'))
