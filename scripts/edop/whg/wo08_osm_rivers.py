"""WO-08 A5: a river line from OpenStreetMap for every river Natural Earth can name in the profile (S3.1 and S3.3).

Overpass queries of BATCH rivers each, by Wikidata Q-id (the relations tagged with it), stored as a simplified line under
output/edop/whg/wo08_osm/<qid>.json; `load_table` then writes them to gaz.osm_river_lines. The profile shows a river's
name only when this line passes within GATE_KM of the reach (wo07_rivers). OSM data are under the ODbL: attribute them.
Run from the repo root: python -m scripts.edop.whg.wo08_osm_rivers   (resumable; about 40 s per batch of 10)
"""
import json
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import certifi
import pandas as pd
from shapely.geometry import LineString, MultiLineString

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output' / 'edop' / 'whg' / 'wo08_osm'
URL = 'https://overpass-api.de/api/interpreter'
UA = 'EDOPS-research/0.1 (WHG profile river names)'
GATE_KM = 3.0          # the OSM line must pass within this distance of the reach (sample: passes <= 2.89 km, blocks >= 8.7 km)
SIMPLIFY_DEG = 0.0005  # about 50 m
RETRY_PAUSES = (20, 40, 80)
BATCH = 10             # rivers per query (WO-08a: 10 in 37 s against 513 s one by one, the same lines)


def qids():
    """Every Natural Earth river with a Wikidata id (WO-08a; WO-08 took only those near the research points)."""
    from app.db.connection import db_connect
    with db_connect() as conn:
        rows = conn.execute("SELECT wikidataid, min(name) FROM gaz.ne_rivers_10m WHERE coalesce(wikidataid, '') <> '' GROUP BY 1 ORDER BY 1").fetchall()
    return pd.DataFrame(rows, columns=['qid', 'name'])


def _query(query):
    req = urllib.request.Request(URL, data=urllib.parse.urlencode({'data': query}).encode(), headers={'User-Agent': UA})
    ctx = ssl.create_default_context(cafile=certifi.where())
    for pause in (*RETRY_PAUSES, None):
        try:
            with urllib.request.urlopen(req, timeout=680, context=ctx) as f:
                return f.read()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
            if pause is None:
                raise
            time.sleep(pause)


def fetch_batch(batch):
    """{qid: (bytes, relations, lines)} for several rivers in one query; each is still an exact Wikidata lookup."""
    raw = _query('[out:json][timeout:600];(' + ''.join(f'rel["wikidata"="{q}"]["waterway"];' for q in batch) + ');out geom;')
    out = {q: [0, 0, []] for q in batch}
    for e in json.loads(raw)['elements']:
        q = e.get('tags', {}).get('wikidata')
        if q not in out:
            continue
        out[q][0] += len(json.dumps(e))
        out[q][1] += 1
        out[q][2] += [LineString([(p['lon'], p['lat']) for p in m['geometry']]) for m in e.get('members', [])
                      if m.get('type') == 'way' and m.get('geometry') and len(m['geometry']) >= 2]
    return {q: tuple(v) for q, v in out.items()}


def fetch(qid):
    return fetch_batch([qid])[qid]


def build(limit=None):
    """Fetch every river not yet stored as ok or none, BATCH at a time; resumable. limit: stop after that many batches."""
    OUT.mkdir(parents=True, exist_ok=True)
    todo = qids()
    names = dict(zip(todo.qid, todo.name))
    left = [q for q in todo.qid if not ((OUT / f'{q}.json').exists() and json.loads((OUT / f'{q}.json').read_text()).get('status') in ('ok', 'none'))]
    batches = [left[i:i + BATCH] for i in range(0, len(left), BATCH)][:limit]
    print(f'{len(left)} rivers to fetch in {len(batches)} batches', flush=True)
    for k, batch in enumerate(batches, 1):
        t0 = time.perf_counter()
        try:
            res, err = fetch_batch(batch), None
        except Exception as e:
            res, err = {}, str(e)[:200]
        secs = round(time.perf_counter() - t0, 1)
        for q in batch:
            rec = dict(qid=q, ne_name=names[q], secs=secs, batch=len(batch))
            if err:
                rec.update(status='error', error=err)
            else:
                nbytes, nrel, lines = res[q]
                rec.update(status='ok' if lines else 'none', bytes=nbytes, n_rel=nrel, n_ways=len(lines),
                           wkt=MultiLineString(lines).simplify(SIMPLIFY_DEG).wkt if lines else None)
            (OUT / f'{q}.json').write_text(json.dumps(rec))
        st = pd.Series([json.loads((OUT / f'{q}.json').read_text())['status'] for q in batch]).value_counts().to_dict()
        print(f'batch {k}/{len(batches)}: {st} in {secs}s', flush=True)
        time.sleep(5)


CREATE_SQL = """
CREATE TABLE IF NOT EXISTS gaz.osm_river_lines (
    qid     text PRIMARY KEY,
    ne_name text,
    n_ways  integer,
    geom    geometry(MultiLineString, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS osm_river_lines_geom_gix ON gaz.osm_river_lines USING gist (geom);
"""


def load_table(conn):
    """Write every stored river that has a line to gaz.osm_river_lines (replaces the rows; additive table)."""
    conn.execute(CREATE_SQL)
    conn.execute('DELETE FROM gaz.osm_river_lines')
    n = 0
    for fp in sorted(OUT.glob('Q*.json')):
        r = json.loads(fp.read_text())
        if r.get('status') == 'ok':
            conn.execute('INSERT INTO gaz.osm_river_lines (qid, ne_name, n_ways, geom) VALUES (%s, %s, %s, ST_Multi(ST_GeomFromText(%s, 4326)))',
                         (r['qid'], r['ne_name'], r['n_ways'], r['wkt']))
            n += 1
    conn.commit()
    conn.execute('ANALYZE gaz.osm_river_lines')
    conn.commit()
    return n


if __name__ == '__main__':
    import sys
    build(int(sys.argv[1]) if len(sys.argv) > 1 else None)
    recs = [json.loads(fp.read_text()) for fp in OUT.glob('Q*.json')]
    print('status:', pd.Series([r['status'] for r in recs]).value_counts().to_dict(), '| rivers wanted:', len(qids()))
