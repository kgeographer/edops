"""whgm WO-02: the ten sample places through the request-time profile core (profile_request.build_profile) against the stored
records in app/static/profiles: every section's filled text and every unit's text must match word for word. The saved river
files under output/ are made unavailable, so only the tracked stopgap rows can supply river sentences. A place with no basin
(Tristan da Cunha) must raise NoBasinsError, as the route's 404.

Usage: python -m scripts.edop.whgmodal.whgm_wo02_sample_match
"""
import json
from pathlib import Path

from fastapi.testclient import TestClient

from scripts.edop.areas.engine import NoBasinsError
from scripts.edop.whg import profile_request as PR
from scripts.edop.whg import wo07_rivers as RV
from scripts.shared.db_utils import db_connect

DIR = Path(__file__).resolve().parents[3] / 'app' / 'static' / 'profiles'


def main():
    RV.RIVERS_CSV = DIR / 'no_such_rivers.csv'            # output/ river files unavailable: only the tracked stopgap is read
    RV.LABELS_CSV = DIR / 'no_such_labels.csv'
    from app.main import app
    n_ok, L = 0, []
    with TestClient(app):                                    # runs the app's startup (indices, codebook), as the route will have
        conn = db_connect()
        for p in json.loads((DIR / 'index.json').read_text()):
            rec = json.loads((DIR / f'{p["slug"]}.json').read_text())
            try:
                new, moved = PR.build_profile(conn, rec['lat'], rec['lon'], 6, rec['place'])
            except NoBasinsError as e:
                ok = rec['no_basin']
                n_ok += ok
                L.append(f'{rec["place"]}: {"no basin, as stored" if ok else "UNEXPECTED NoBasinsError"} ({e.reason})')
                continue
            if rec['no_basin']:
                L.append(f'{rec["place"]}: stored as no basin, but a profile was built')
                continue
            sa = {s['id']: s['filled'] for s in rec['sections']}
            sb = {s['id']: s['filled'] for s in new['sections']}
            ua = {u: v['text'] for u, v in rec['units'].items()}
            ub = {u: v['text'] for u, v in new['units'].items()}
            diff = sorted(k for k in set(sa) | set(sb) if sa.get(k) != sb.get(k))
            udiff = sorted(k for k in set(ua) | set(ub) if ua.get(k) != ub.get(k))
            same = not diff and not udiff and new['hybas_id'] == rec['hybas_id']
            n_ok += same
            L.append(f'{rec["place"]}: {"identical" if same else "DIFFERS"}' + ('' if same else f' | sections {diff} | units {udiff}'))
            for u in udiff[:6]:
                L.append(f'    {u}\n      stored: {ua.get(u)}\n      new:    {ub.get(u)}')
    print(f'{n_ok} of 10 match\n' + '\n'.join(L))


main()
