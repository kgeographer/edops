"""whgm WO-05: where tight loci fall among basins, at Level 6 and Level 8.

Reads docs/edop/_v1/whgmodal/whgm_wo05_loci_fixture.json. For every member and level: the basin the routes would use
(engine.resolve_point, so the 5 km snap applies as it does live), the distance to that basin's edge and to the nearest
other basin. Per locus: distinct basins, members per basin, the smallest level at which one basin holds every member,
the majority basin. The members' convex hull is resolved with engine.resolve_polygon (the resolver behind
/api/signature?scope=area). One PNG per locus and level that splits.

Usage: python -m scripts.edop.whgmodal.whgm_wo05_loci
Writes output/edop/whgmodal/wo05/{members,loci,hull}.csv and docs/edop/_v1/whgmodal/wo05_maps/*.png
"""
import json
import math
from collections import Counter
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from shapely import wkt as shp_wkt

from scripts.edop.areas import engine as E
from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / 'docs/edop/_v1/whgmodal/whgm_wo05_loci_fixture.json'
OUT = ROOT / 'output/edop/whgmodal/wo05'
MAPS = ROOT / 'docs/edop/_v1/whgmodal/wo05_maps'
LEVELS = (6, 8)
TABLE = {6: 'public.basin06', 8: 'public.basin08'}


def pt_sql(lon, lat):
    return f"ST_SetSRID(ST_MakePoint({float(lon)}, {float(lat)}), 4326)"


def member_row(conn, m, level):
    """Basin used for this member at this level, and its distances (km)."""
    t = TABLE[level]
    try:
        _, _, moved = E.resolve_point(m['lat'], m['lon'], level, conn)
    except E.NoBasinsError as e:
        return dict(hybas_id=None, moved_m=None, edge_km=None, other_km=None, note=f'no basin: {e}')
    pt = pt_sql(m['lon'], m['lat'])
    if moved:
        hid = int(moved['hybas_id'])
    else:
        hid = int(conn.execute(f"SELECT hybas_id FROM {t} WHERE ST_Contains(geom, {pt}) LIMIT 1").fetchone()[0])
    edge = conn.execute(f"SELECT ST_Distance(ST_Boundary(geom)::geography, {pt}::geography) / 1000 "
                        f"FROM {t} WHERE hybas_id = %s", (hid,)).fetchone()[0]
    other = conn.execute(f"SELECT min(d) FROM (SELECT ST_Distance(geom::geography, {pt}::geography) / 1000 AS d "
                         f"FROM {t} WHERE hybas_id <> %s ORDER BY geom <-> {pt} LIMIT 5) s", (hid,)).fetchone()[0]
    return dict(hybas_id=hid, moved_m=None if not moved else moved['distance_m'],
                edge_km=round(float(edge), 3), other_km=round(float(other), 3), note='')


def hull_of(conn, members):
    pts = ', '.join(pt_sql(m['lon'], m['lat']) for m in members)
    r = conn.execute(f"SELECT ST_AsText(h), GeometryType(h), ST_Area(h::geography) / 1e6 "
                     f"FROM (SELECT ST_ConvexHull(ST_Collect(ARRAY[{pts}])) AS h) s").fetchone()
    return r[0], r[1], float(r[2])


def hull_rows(conn, key, hwkt, htype, harea):
    rows = []
    for level in LEVELS:
        if htype in ('POLYGON', 'MULTIPOLYGON') and harea > 0:
            bs = E.resolve_polygon(hwkt, f'{level:02d}', conn)
            for r in bs.itertuples():
                rows.append(dict(locus=key, level=level, hull_type=htype, hull_km2=round(harea, 3),
                                 hybas_id=int(r.hybas_id), share=round(float(r.weight), 4)))
            rows.append(dict(locus=key, level=level, hull_type=htype, hull_km2=round(harea, 3),
                             hybas_id=None, share=round(1 - float(bs['weight'].sum()), 4)))  # no basin (sea)
        else:   # a point or a line: no area, so no share; list what it touches
            hids = [int(x[0]) for x in conn.execute(
                f"SELECT hybas_id FROM {TABLE[level]} WHERE ST_Intersects(geom, ST_GeomFromText(%s, 4326))",
                (hwkt,)).fetchall()]
            for h in hids or [None]:
                rows.append(dict(locus=key, level=level, hull_type=htype, hull_km2=0.0, hybas_id=h, share=None))
    return rows


def draw_map(conn, locus, level, mdf, hwkt):
    lons, lats = [m['lon'] for m in locus['members']], [m['lat'] for m in locus['members']]
    lat0 = sum(lats) / len(lats)
    kx = 111.32 * math.cos(math.radians(lat0))   # km per degree of longitude
    span_km = max((max(lons) - min(lons)) * kx, (max(lats) - min(lats)) * 111.32, 1.0)
    pad = max(span_km * 0.6, 2.0)
    w, e = min(lons) - pad / kx, max(lons) + pad / kx
    s, n = min(lats) - pad / 111.32, max(lats) + pad / 111.32
    env = f"ST_MakeEnvelope({w}, {s}, {e}, {n}, 4326)"
    basins = gpd.read_postgis(f"SELECT hybas_id, ST_Intersection(geom, {env}) AS geom FROM {TABLE[level]} "
                              f"WHERE geom && {env} AND ST_Intersects(geom, {env})", conn, geom_col='geom')
    basins['hybas_id'] = basins['hybas_id'].astype('int64')
    rivers = gpd.read_postgis(f"SELECT ord_clas, ST_Intersection(geom, {env}) AS geom FROM gaz.rivers "
                              f"WHERE geom && {env}", conn, geom_col='geom')
    counts = Counter(mdf['hybas_id'])
    tints = ['#f6d7a7', '#b9dcc4', '#c9c3e6', '#f2b8b5', '#bcd5ec']
    fig, ax = plt.subplots(figsize=(6.5, 6.5), facecolor='white')
    for i, (hid, _) in enumerate(counts.most_common()):
        basins[basins.hybas_id == hid].plot(ax=ax, color=tints[i % len(tints)], linewidth=0)
    basins.boundary.plot(ax=ax, color='#333333', linewidth=1.2)
    if len(rivers):
        rivers.plot(ax=ax, color='#5b8fc7', linewidth=rivers['ord_clas'].map(lambda o: max(0.4, 2.2 - 0.3 * o)), alpha=0.7, label='rivers (HydroRIVERS)')
    h = shp_wkt.loads(hwkt)
    if h.geom_type == 'Polygon':
        ax.plot(*h.exterior.xy, color='#c0392b', linestyle='--', linewidth=1.2, label='members\' convex hull')
    ax.scatter(lons, lats, s=28, color='black', zorder=5, label='members')
    seen = Counter()
    for m in locus['members']:   # coincident members are listed one under another
        k = (m['lon'], m['lat'])
        ax.annotate(m['id'], (m['lon'], m['lat']), xytext=(5, -3 - 8 * seen[k]), textcoords='offset points',
                    fontsize=6, color='#000000', zorder=6)
        seen[k] += 1
    for r in basins.itertuples():
        if r.geom.is_empty:
            continue
        c = r.geom.representative_point()
        lab = f'{r.hybas_id}' + (f'\n{counts[r.hybas_id]} member(s)' if r.hybas_id in counts else '')
        ax.annotate(lab, (c.x, c.y), fontsize=7, ha='center', color='#222222')
    sb = 1 if span_km < 8 else 5   # scale bar, km
    x0, y0 = w + (e - w) * 0.05, s + (n - s) * 0.05
    ax.plot([x0, x0 + sb / kx], [y0, y0], color='black', linewidth=3)
    ax.annotate(f'{sb} km', (x0 + sb / kx / 2, y0), xytext=(0, 4), textcoords='offset points', ha='center', fontsize=8)
    ax.set_xlim(w, e); ax.set_ylim(s, n)
    ax.set_aspect(1 / math.cos(math.radians(lat0)))
    ax.set_title(f"{locus['title']}: Level {level} basins, {len(lons)} members", fontsize=10)
    ax.legend(loc='upper right', fontsize=7, frameon=True)
    ax.tick_params(labelsize=7)
    path = MAPS / f"whgm_wo05_{locus['key']}_L{level}.png"
    fig.savefig(path, dpi=130, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    MAPS.mkdir(parents=True, exist_ok=True)
    fx = json.loads(FIXTURE.read_text())
    conn = db_connect()
    members, loci, hulls, maps = [], [], [], []
    for locus in fx['loci']:
        for m in locus['members']:
            for level in LEVELS:
                members.append(dict(locus=locus['key'], id=m['id'], type=m.get('type', ''), lon=m['lon'], lat=m['lat'],
                                    level=level, **member_row(conn, m, level)))
        hwkt, htype, harea = hull_of(conn, locus['members'])
        hulls += hull_rows(conn, locus['key'], hwkt, htype, harea)
        mdf_all = pd.DataFrame([r for r in members if r['locus'] == locus['key']])
        one = {}
        for level in LEVELS:
            mdf = mdf_all[mdf_all.level == level]
            c = Counter(mdf['hybas_id'])
            one[level] = len(c) == 1
            top, ntop = c.most_common(1)[0]
            loci.append(dict(locus=locus['key'], level=level, members=len(mdf), basins=len(c),
                             per_basin='; '.join(f'{h}: {k}' for h, k in c.most_common()),
                             majority=None if len(c) == 1 else top,
                             majority_tied=len(c) > 1 and sum(1 for k in c.values() if k == ntop) > 1,
                             moved=int(mdf['moved_m'].notna().sum())))
            if len(c) > 1:
                maps.append(draw_map(conn, locus, level, mdf, hwkt))
        smallest = 8 if one[8] else (6 if one[6] else None)
        for r in loci[-2:]:
            r['smallest_level_one_basin'] = smallest
    conn.close()
    pd.DataFrame(members).to_csv(OUT / 'members.csv', index=False)
    pd.DataFrame(loci).to_csv(OUT / 'loci.csv', index=False)
    pd.DataFrame(hulls).to_csv(OUT / 'hull.csv', index=False)
    with pd.option_context('display.width', 200, 'display.max_columns', 20, 'display.max_rows', 200):
        print(pd.DataFrame(members).drop(columns=['lon', 'lat']).to_string(index=False))
        print(); print(pd.DataFrame(loci).to_string(index=False))
        print(); print(pd.DataFrame(hulls).to_string(index=False))
    print('\nmaps:', *[str(p.relative_to(ROOT)) for p in maps], sep='\n  ')


if __name__ == '__main__':
    main()
