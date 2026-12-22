"""whgm WO-08a item 2: what the 878 OpenStreetMap river lines change in the profile text (S3.1 and S3.3).

Each place is profiled twice through the route, name-free as WHG calls it: with the river lines limited to the 115 of WO-08
(output/edop/whgmodal/wo08a/osm_before_qids.txt) and with all of gaz.osm_river_lines. No rule changes; nothing is written to
the database (the query-log write is skipped). Places: the samples at Levels 6 and 8, the four WO-06 loci at Level 8, places on
large rivers, and 200 GeoNames cities (a fixed draw) at Level 8. Writes changes.json and prints a count.
Run from the repo root: python -m scripts.edop.whgmodal.whgm_wo08a_river_changes
"""
import json
from pathlib import Path

from fastapi.testclient import TestClient

from app import query_log
from app.db.connection import db_connect
from app.main import app
from scripts.edop.whg import wo07_rivers as RV

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output' / 'edop' / 'whgmodal' / 'wo08a'
PROFILES = ROOT / 'app' / 'static' / 'profiles'
FIXTURE = ROOT / 'docs' / 'edop' / '_v1' / 'whgmodal' / 'whgm_wo05_loci_fixture.json'
BIG_RIVERS = [('Khartoum', 15.5007, 32.5599), ('Cairo', 30.0444, 31.2357), ('Baghdad', 33.3152, 44.3661), ('Varanasi', 25.3176, 82.9739),
              ('Wuhan', 30.5928, 114.3055), ('Kinshasa', -4.4419, 15.2663), ('Manaus', -3.1190, -60.0217)]
N_CITIES = 200


def places():
    P = []
    for s in json.loads((PROFILES / 'index.json').read_text()):
        if s['no_basin']:
            continue
        r = json.loads((PROFILES / f"{s['slug']}.json").read_text())
        P += [dict(group='sample', label=s['place'], lat=r['lat'], lon=r['lon'], level=lv) for lv in (6, 8)]
    P += [dict(group='big river', label=n, lat=la, lon=lo, level=8) for n, la, lo in BIG_RIVERS]
    with db_connect() as c:
        P += [dict(group='city', label=f'{n} ({cc})', lat=la, lon=lo, level=8) for n, cc, la, lo in
              c.execute('SELECT name, ccode, lat, lon FROM gaz.geonames_cities ORDER BY md5(gnid::text) LIMIT %s', (N_CITIES,))]
    for l in json.loads(FIXTURE.read_text())['loci']:
        if l['key'] in ('koblenz', 'khartoum', 'porto', 'bangor'):
            P.append(dict(group='locus', label=l['key'].title(), points=[[m['lon'], m['lat']] for m in l['members']], level=8))
    return P


def rivers(c, p):
    r = (c.post('/api/profile', json=dict(points=p['points'], level=8)) if 'points' in p
         else c.get('/api/profile', params=dict(lat=p['lat'], lon=p['lon'], level=p['level'])))
    if r.status_code != 200:
        return {'status': r.status_code}
    d = r.json()
    s3 = next((s for s in d['sections'] if s['id'] == 'S3'), {'text': ''})['text']
    return dict(hybas_id=d['hybas_id'], s3=s3)


def main():
    query_log._write = lambda row: None
    old = set((OUT / 'osm_before_qids.txt').read_text().split())
    P = places()
    with TestClient(app) as c:
        RV._osm()
        full = dict(RV._OSM)
        for tag, keep in (('old', old), ('new', None)):
            RV._OSM.clear()
            RV._OSM.update({q: g for q, g in full.items() if keep is None or q in keep or q == ''})
            for k, p in enumerate(P, 1):
                p[tag] = rivers(c, p)
                if k % 50 == 0:
                    print(tag, k, '/', len(P), flush=True)
    changed = [p for p in P if p['old'] != p['new']]
    (OUT / 'changes.json').write_text(json.dumps(dict(places=len(P), changed=changed, all=P), ensure_ascii=False, indent=1))
    by = {}
    for p in P:
        by.setdefault(p['group'], [0, 0])[0] += 1
        by[p['group']][1] += p['old'] != p['new']
    print({g: f'{n2} of {n1} changed' for g, (n1, n2) in by.items()})


if __name__ == '__main__':
    main()
