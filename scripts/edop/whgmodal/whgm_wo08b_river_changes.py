"""whgm WO-08b item 3: what keeping the nearer river (templates v29) changes in S3, against WO-08a's text.

The same 231 places as whgm_wo08a_river_changes.py, profiled now through the route (name-free, all river lines), compared
with WO-08a's text for each (output/edop/whgmodal/wo08a/changes.json, 'new'). Writes output/edop/whgmodal/wo08b/changes.json.
Run from the repo root: python -m scripts.edop.whgmodal.whgm_wo08b_river_changes
"""
import json
from pathlib import Path

from fastapi.testclient import TestClient

from app import query_log
from app.main import app
from scripts.edop.whgmodal.whgm_wo08a_river_changes import rivers

ROOT = Path(__file__).resolve().parents[3]
BEFORE = ROOT / 'output' / 'edop' / 'whgmodal' / 'wo08a' / 'changes.json'
OUT = ROOT / 'output' / 'edop' / 'whgmodal' / 'wo08b'


def main():
    query_log._write = lambda row: None
    P = json.loads(BEFORE.read_text())['all']
    with TestClient(app) as c:
        for p in P:
            p['old'], p['new'] = p['new'], rivers(c, p)
    changed = [p for p in P if p['old'] != p['new']]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'changes.json').write_text(json.dumps(dict(places=len(P), changed=changed), ensure_ascii=False, indent=1))
    by = {}
    for p in P:
        by.setdefault(p['group'], [0, 0])[0] += 1
        by[p['group']][1] += p['old'] != p['new']
    print({g: f'{n2} of {n1} changed' for g, (n1, n2) in by.items()})


if __name__ == '__main__':
    main()
