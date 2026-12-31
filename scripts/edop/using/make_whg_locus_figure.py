"""Using EDOPS, WHG page, figure 02: how POST /api/profile treats several points for one place (Khartoum, Level 8).

Asks the running app for the locus result (medoid, points used and set aside, other basins and their relation), so the
figure shows what the endpoint does; draws basins and rivers from the database. Redraws the WO-05 Khartoum map for the page.

Usage: python -m scripts.edop.using.make_whg_locus_figure [--base http://localhost:8000]
Writes app/static/images/using/whg_fig02.jpg
"""
import argparse
import io
import json
import math
import urllib.request
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from PIL import Image

from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / 'docs/edop/_v1/whgmodal/whgm_wo05_loci_fixture.json'
OUT = ROOT / 'app/static/images/using/whg_fig02.jpg'
RELATION_WORDS = {'dn1': 'this basin drains into it', 'dnN': "this basin's water reaches it through others",
                  'up1': 'it drains into this basin', 'upN': "its water reaches this basin through others",
                  'same': "its water meets this basin's farther downstream",
                  'same_next': "its water joins this basin's\nin the next basin downstream", 'other': 'it drains separately'}


def locus_result(base, points):
    req = urllib.request.Request(f'{base}/api/profile', data=json.dumps({'points': points, 'level': 8}).encode(),
                                 headers={'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='http://localhost:8000')
    base = ap.parse_args().base
    fx = json.loads(FIXTURE.read_text())
    members = next(l for l in fx['loci'] if l['key'] == 'khartoum')['members']
    prof = locus_result(base, [[m['lon'], m['lat']] for m in members])
    assert prof['level_served'] == 8, prof['level_served']
    loc = prof['locus']
    md, used, aside, others = loc['medoid'], loc['points_used'], loc['points_set_aside'], loc['other_basins']

    lat0 = md['lat']
    kx = 111.32 * math.cos(math.radians(lat0))
    allpts = used + aside
    pad = 4.0   # km beyond the outermost points; the extent is then made square
    cx = (min(p['lon'] for p in allpts) + max(p['lon'] for p in allpts)) / 2
    cy = (min(p['lat'] for p in allpts) + max(p['lat'] for p in allpts)) / 2
    half = max((max(p['lon'] for p in allpts) - min(p['lon'] for p in allpts)) * kx,
               (max(p['lat'] for p in allpts) - min(p['lat'] for p in allpts)) * 111.32) / 2 + pad
    w, e, s, n = cx - half / kx, cx + half / kx, cy - half / 111.32, cy + half / 111.32
    env = f'ST_MakeEnvelope({w}, {s}, {e}, {n}, 4326)'
    conn = db_connect()
    basins = gpd.read_postgis(f'SELECT hybas_id::bigint AS hybas_id, ST_Intersection(geom, {env}) AS geom FROM public.basin08 '
                              f'WHERE geom && {env}', conn, geom_col='geom')
    rivers = gpd.read_postgis(f'SELECT ord_clas, ST_Intersection(geom, {env}) AS geom FROM gaz.rivers WHERE geom && {env}',
                              conn, geom_col='geom')
    circle = gpd.read_postgis(f"SELECT ST_Buffer(ST_SetSRID(ST_MakePoint({md['lon']}, {md['lat']}), 4326)::geography, 5000)::geometry AS geom",
                              conn, geom_col='geom')
    conn.close()
    basins = basins[~basins.geometry.is_empty]
    rivers = rivers[~rivers.geometry.is_empty]

    other_ids = {o['hybas_id']: o for o in others}
    fig, ax = plt.subplots(figsize=(8, 8), facecolor='white')
    basins.plot(ax=ax, aspect=None, color='#f4f4f1', linewidth=0)
    basins[basins.hybas_id == md['hybas_id']].plot(ax=ax, aspect=None, color='#e9c98f', linewidth=0)
    basins[basins.hybas_id.isin(other_ids)].plot(ax=ax, aspect=None, color='#cfe3d4', linewidth=0)
    basins.boundary.plot(ax=ax, aspect=None, color='#6b6b6b', linewidth=0.8)
    if len(rivers):
        rivers.plot(ax=ax, aspect=None, color='#4f86c0', linewidth=rivers['ord_clas'].map(lambda o: max(0.5, 3.2 - 0.45 * o)), alpha=0.85)
    circle.boundary.plot(ax=ax, aspect=None, color='#7a4a8a', linewidth=1.1, linestyle=(0, (5, 3)))

    rest = [p for p in used[1:]]
    ax.scatter([p['lon'] for p in rest], [p['lat'] for p in rest], s=46, color='#222222', zorder=6)
    ax.scatter([md['lon']], [md['lat']], s=210, marker='*', color='#b03a2e', edgecolor='white', linewidth=0.8, zorder=7)
    ax.scatter([p['lon'] for p in aside], [p['lat'] for p in aside], s=60, facecolor='white', edgecolor='#222222', linewidth=1.4, zorder=6)

    halo = [pe.withStroke(linewidth=3, foreground='white')]
    lab = dict(fontsize=9.5, color='#222222', zorder=8, path_effects=halo)
    ax.annotate('medoid', (md['lon'], md['lat']), xytext=(10, -4), textcoords='offset points', **lab)
    for p in aside:
        ax.annotate(f"set aside:\n{p['km']:.1f} km from the medoid", (p['lon'], p['lat']), xytext=(-9, -6),
                    textcoords='offset points', va='top', ha='right', **lab)
    mb = basins[basins.hybas_id == md['hybas_id']].geometry.union_all()
    ax.annotate('profiled basin', (0.21, 0.335), xycoords='axes fraction', ha='center', fontsize=10.5,
                fontweight='bold', color='#6b4a12', zorder=8, path_effects=halo)
    for hid, o in other_ids.items():
        g = basins[basins.hybas_id == hid].geometry.union_all().centroid
        key = 'same_next' if o['relation'] == 'same' and o.get('same_next_basin') else o['relation']
        ax.annotate(f"named in the profile:\n{RELATION_WORDS[key]}", (g.x + 0.8 / kx, g.y + 2.2 / 111.32), ha='center', fontsize=9.5,
                    color='#2f5a3a', zorder=8, path_effects=halo)

    x0, y0 = w + (e - w) * 0.05, s + (n - s) * 0.04
    ax.plot([x0, x0 + 5 / kx], [y0, y0], color='black', linewidth=3)
    ax.annotate('5 km', (x0 + 2.5 / kx, y0), xytext=(0, 5), textcoords='offset points', ha='center', fontsize=9)
    ax.set_xlim(w, e); ax.set_ylim(s, n)
    ax.set_aspect(1 / math.cos(math.radians(lat0)))
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color('#999999')
    handles = [Line2D([], [], marker='*', color='#b03a2e', markersize=13, linestyle='', label='medoid (most central point)'),
               Line2D([], [], marker='o', color='#222222', markersize=7, linestyle='', label='other points used'),
               Line2D([], [], marker='o', markerfacecolor='white', markeredgecolor='#222222', markersize=7, linestyle='',
                      label='point set aside'),
               Line2D([], [], color='#7a4a8a', linestyle=(0, (5, 3)), label='5 km from the medoid'),
               Patch(color='#e9c98f', label='basin profiled'), Patch(color='#cfe3d4', label='other basin named'),
               Line2D([], [], color='#4f86c0', linewidth=2, label='rivers (HydroRIVERS)')]
    ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=8.5, frameon=False)
    ax.set_title("Six points for Khartoum (Level 8): one basin profiled, one named, one point set aside",
                 fontsize=10.5, loc='left')

    buf = io.BytesIO()
    fig.savefig(buf, dpi=160, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    buf.seek(0)
    Image.open(buf).convert('RGB').save(OUT, 'JPEG', quality=85, optimize=True)
    print(OUT.relative_to(ROOT), f"{OUT.stat().st_size // 1024} KB")


if __name__ == '__main__':
    main()
