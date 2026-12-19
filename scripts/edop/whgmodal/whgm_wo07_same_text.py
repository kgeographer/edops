"""whgm WO-07: Level 6 same-text check. Saves (--save) or compares the profiles of a fixed set of requests against the local
server: the ten stored places by GET, the WO-06 locus bodies by POST, a Level 8 request, an offshore point and open water."""
import glob, json, os, re, sys, urllib.parse, urllib.request

B = 'http://localhost:8000/api/profile'
OUT = 'output/edop/whgmodal/wo07/baseline'
VOLATILE = {'generated', 'provenance'}   # a timestamp, and the scripts' git state (changes with any edit or commit)
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')


def call(q=None, body=None):
    if body is not None:
        req = urllib.request.Request(B, json.dumps(dict(body, explain=True)).encode(), {'Content-Type': 'application/json'})
    else:
        req = f'{B}?{q}&explain=true&src=ui_aux'
    try:
        r = urllib.request.urlopen(req, timeout=300); return json.load(r)
    except urllib.error.HTTPError as e:
        return json.load(e)


def requests():
    idx = json.load(open('app/static/profiles/index.json'))
    for p in (idx['places'] if isinstance(idx, dict) else idx):
        rec = json.load(open(f"app/static/profiles/{p['slug']}.json"))
        if 'locus' in rec or rec.get('lat') is None:
            continue
        nm = urllib.parse.quote(p.get('name') or rec.get('place') or '')
        yield f"get_{p['slug']}", dict(q=f"lat={rec['lat']}&lon={rec['lon']}&level=6&name={nm}")
    for f in sorted(glob.glob('output/edop/whgmodal/wo06/*_body.json')):
        yield f"post_{os.path.basename(f).replace('_body.json', '')}", dict(body=json.load(open(f)))
    for k, q in [('level8_tbilisi', 'lat=41.72&lon=44.79&level=8'), ('offshore_pevensey', 'lat=50.80&lon=0.37&level=6'),
                 ('openwater', 'lat=0&lon=-140&level=6')]:
        yield f'get_{k}', dict(q=q)


def diff(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in VOLATILE:
                continue
            yield from diff(a.get(k), b.get(k), f'{path}.{k}')
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from diff(x, y, f'{path}[{i}]')
    elif path.endswith('.citation') and isinstance(a, str) and isinstance(b, str):
        if DATE.sub('', a) != DATE.sub('', b):      # the citation carries the generation date
            yield path
    elif a != b:
        yield path


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    bad = 0
    for name, kw in requests():
        d = call(**kw)
        if '--save' in sys.argv:
            json.dump(d, open(f'{OUT}/{name}.json', 'w'), indent=1); print('saved', name); continue
        paths = list(diff(json.load(open(f'{OUT}/{name}.json')), d))
        bad += bool(paths)
        print(('same ' if not paths else 'DIFF ') + name + ('' if not paths else ': ' + ', '.join(paths[:6])))
    sys.exit(1 if bad else 0)
