"""whgm WO-01, item 2a: the ecoregion queries on geom_valid (wo08_units.SHARES_SQL, NEXT_SQL) against the original queries
(ST_MakeValid at query time, kept below as text), on the 50 basins of item 1 and the ten sample places.

Compares: the ecoregions and their order, the largest difference in share, and for the nearest-ecoregion query the id and the
largest difference in km. Reports total times of both. Usage: python -m scripts.edop.whgmodal.whgm_wo01_geom_valid_compare
"""
import time
from pathlib import Path

import pandas as pd

from scripts.edop.whg import wo03_common as C
from scripts.edop.whg import wo08_units as U
from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]

ORIG_SHARES = """
SELECT e.eco_id::bigint, e.eco_name, ST_Area(ST_Intersection(b.geom, ev.g)::geography) / ST_Area(b.geom::geography) AS share
FROM public.basin06 b
JOIN gaz."Ecoregions2017" e ON e.geom && b.geom
CROSS JOIN LATERAL (SELECT CASE WHEN e.eco_id = ANY(%s) THEN ST_MakeValid(e.geom) ELSE e.geom END AS g) ev
WHERE b.hybas_id = %s AND ST_Intersects(ev.g, b.geom)"""

ORIG_NEXT = """
SELECT e.eco_id::bigint, e.eco_name, ST_Distance(ev.g::geography, p.g::geography) / 1000.0 AS km
FROM gaz."Ecoregions2017" e
CROSS JOIN LATERAL (SELECT CASE WHEN e.eco_id = ANY(%(inv)s) THEN ST_MakeValid(e.geom) ELSE e.geom END AS g) ev
CROSS JOIN (SELECT ST_SetSRID(ST_MakePoint(%(lon)s, %(lat)s), 4326) AS g) p
WHERE ST_DWithin(e.geom, p.g, %(deg)s) AND e.eco_id <> %(own)s
ORDER BY km LIMIT 1"""


def main():
    conn = db_connect()
    d = pd.read_csv(ROOT / 'output/edop/whgmodal/wo01/item1_stage_times.csv')
    pts = list(zip(d['hid'], d['lat'], d['lon']))
    for name, (lat, lon) in C.PLACES.items():
        r = conn.execute('SELECT hybas_id FROM public.basin06 WHERE ST_Intersects(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) LIMIT 1', (lon, lat)).fetchone()
        if r:
            pts.append((int(r[0]), lat, lon))
    inv = U.invalid_ids(conn)
    n_same, worst, t_old, t_new = 0, 0.0, 0.0, 0.0
    nx_same, nx_worst, nx_old, nx_new = 0, 0.0, 0.0, 0.0
    for hid, lat, lon in pts:
        t0 = time.perf_counter()
        a = sorted(((int(x), y, float(z)) for x, y, z in conn.execute(ORIG_SHARES, (inv, int(hid))).fetchall() if z and z > 0), key=lambda r: -r[2])
        t_old += time.perf_counter() - t0
        t0 = time.perf_counter(); b = U.eco_shares(conn, hid); t_new += time.perf_counter() - t0
        n_same += [x[:2] for x in a] == [x[:2] for x in b]
        worst = max([worst] + [abs(x[2] - y[2]) for x, y in zip(a, b)])
        own = a[0][0] if a else None
        t0 = time.perf_counter()
        ra = conn.execute(ORIG_NEXT, dict(inv=inv, lon=lon, lat=lat, deg=U.SEARCH_DEG, own=own)).fetchone()
        nx_old += time.perf_counter() - t0
        t0 = time.perf_counter(); rb = U.next_ecoregion(conn, lat, lon, own); nx_new += time.perf_counter() - t0
        nx_same += (ra is None and rb is None) or (ra is not None and rb is not None and int(ra[0]) == rb[0])
        if ra is not None and rb is not None:
            nx_worst = max(nx_worst, abs(float(ra[2]) - rb[2]))
    print(f'{len(pts)} basins')
    print(f'shares: same ecoregions in the same order {n_same}/{len(pts)} | largest share difference {worst:.2e} | total time original {t_old:.1f}s, geom_valid {t_new:.1f}s')
    print(f'next ecoregion: same id {nx_same}/{len(pts)} | largest km difference {nx_worst:.2e} | total time original {nx_old:.1f}s, geom_valid {nx_new:.1f}s')


main()
