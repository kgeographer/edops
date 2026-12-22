"""whgm WO-08a item 4: the example responses Swagger shows for /api/profile, as WHG calls it (Level 8, no name).

GET Tbilisi and POST Koblenz's seven points, through the app itself; written to app/data/profile/examples/. Rerun when
the templates or the response shape change. The query-log write is skipped. Run from the repo root:
python -m scripts.edop.whgmodal.whgm_wo08a_swagger_examples
"""
import json
from pathlib import Path

from fastapi.testclient import TestClient

from app import query_log
from app.main import app

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'app' / 'data' / 'profile' / 'examples'
FIXTURE = ROOT / 'docs' / 'edop' / '_v1' / 'whgmodal' / 'whgm_wo05_loci_fixture.json'


def main():
    query_log._write = lambda row: None
    koblenz = next(l for l in json.loads(FIXTURE.read_text())['loci'] if l['key'] == 'koblenz')
    OUT.mkdir(parents=True, exist_ok=True)
    with TestClient(app) as c:
        get = c.get('/api/profile', params=dict(lat=41.72, lon=44.79, level=8))
        post = c.post('/api/profile', json=dict(points=[[m['lon'], m['lat']] for m in koblenz['members']], level=8))
    for name, r in (('get_tbilisi_l8', get), ('post_koblenz_l8', post)):
        r.raise_for_status()
        (OUT / f'{name}.json').write_text(json.dumps(r.json(), ensure_ascii=False, indent=1) + '\n')
        print(name, r.json()['hybas_id'], r.json()['level_served'], len(r.content), 'bytes')


if __name__ == '__main__':
    main()
