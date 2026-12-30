"""The Pueblo Migration tile image for /using: the Level 6 map of pueblo_wo01a.ipynb Cell 7, redrawn as an illustration
(no labels, axes or legend; heavier lines and dots). Writes app/static/images/using/pueblo.png, 1600 x 1200 (4:3, the tile placeholders' shape).

    python scripts/edop/using/make_tile_pueblo.py [--host URL]
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests
from matplotlib.patches import FancyArrowPatch

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "app/static/images/using/pueblo.png"
CACHE = ROOT / "output/edop/using"
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
RIVER_FILES = ["ne_10m_rivers_lake_centerlines.geojson", "ne_10m_rivers_north_america.geojson"]
LABELS = [("Cliff Palace", 37.16667, -108.47278), ("Pueblo Bonito", 36.0607, -107.9617),
          ("Taos", 36.43917, -105.54556), ("Walpi", 35.83278, -110.39778)]
COLOR = {"origin": "#c0392b", "earlier": "#e67e22", "destination": "#2471a3", "stayed": "#7d3c98"}

# group, lat, lon (pueblo_wo01a.ipynb Cell 2)
PLACES = [
    ("origin", 37.16667, -108.47278), ("origin", 37.399988, -108.775289),
    ("earlier", 36.0607, -107.9617), ("earlier", 36.8358370, -107.9981235),
    ("destination", 36.43917, -105.54556), ("destination", 36.05333, -106.06889),
    ("destination", 35.97250, -106.09278), ("destination", 35.89056, -106.13278),
    ("destination", 35.80917, -105.97528), ("destination", 35.60889, -106.34472),
    ("destination", 35.782249, -106.274471), ("destination", 35.55000, -105.68444),
    ("stayed", 35.83278, -110.39778),
]


def rings(geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return [p[0] for p in polys]


def lines(geom):
    return [geom["coordinates"]] if geom["type"] == "LineString" else geom["coordinates"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="https://edopsv1a.computingplace.org")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    host, out = args.host, Path(args.out)

    outlines = {}                                   # basin id -> (group, geometry); first group seen wins
    for group, lat, lon in PLACES:
        r = requests.get(f"{host}/api/signature", params=dict(scope="basin", lat=lat, lon=lon, level=6, bands="A"), timeout=120)
        r.raise_for_status()
        s = r.json()
        outlines.setdefault(s["id"], (group, json.loads(s["geom_geojson"])))

    # the notebook's extent, then the tile's 8:5 window from its top (as in the crop)
    xs = [x for _, g in outlines.values() for r in rings(g) for x, _ in r]
    ys = [y for _, g in outlines.values() for r in rings(g) for _, y in r]
    x0, x1, y1 = min(xs) - 0.2, max(xs) + 0.2, max(ys) + 0.2
    y0 = y1 - (x1 - x0) * 3 / 4 / 1.25

    CACHE.mkdir(parents=True, exist_ok=True)
    rivers = []
    for f in RIVER_FILES:
        path = CACHE / f
        if not path.exists():
            path.write_bytes(requests.get(NE + f, timeout=120).content)
        for ft in json.loads(path.read_text())["features"]:
            if ft["geometry"]:
                rivers += [ln for ln in lines(ft["geometry"]) if any(x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1 for x, y in ln)]

    fig = plt.figure(figsize=(8, 6), dpi=200)
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("white")
    for ln in rivers:
        ax.plot([x for x, _ in ln], [y for _, y in ln], color="#3d8fd1", linewidth=1.8, solid_capstyle="round")
    for group, g in outlines.values():
        for r in rings(g):
            ax.plot([x for x, _ in r], [y for _, y in r], color=COLOR[group], linewidth=3.6, solid_joinstyle="round")
    for group, lat, lon in PLACES:
        ax.scatter(lon, lat, color=COLOR[group], s=110, edgecolor="black", linewidth=1.0, zorder=5)
    for name, lat, lon in LABELS:
        ax.annotate(name, (lon, lat), xytext=(9, 7), textcoords="offset points", fontsize=12, color="black", zorder=6)
    # the movement: a short grey arc in the gap between the orange basins and the blue Rio Grande basins
    ax.add_patch(FancyArrowPatch((0.435, 0.642), (0.605, 0.642), transform=ax.transAxes, connectionstyle="arc3,rad=-0.25",
                                 arrowstyle="simple,head_width=2.0,head_length=1.6,tail_width=1.1", mutation_scale=16,
                                 color="#8f8f8f", alpha=0.9, linewidth=0, zorder=7))
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1.25)
    ax.set_axis_off()
    fig.savefig(out, dpi=200, facecolor="white")
    plt.close(fig)
    print(f"{len(outlines)} basins, {len(rivers)} river lines; wrote {out}")


if __name__ == "__main__":
    main()
