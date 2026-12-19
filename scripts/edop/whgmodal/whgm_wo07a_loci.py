"""whgm WO-07a question 4: the WO-06 locus fixtures with the profile at Level 8 (trial store) beside Level 6.

locus.py is Level 6 only (SERVED_LEVEL, public.basin06, profile.flow); here those are redirected for the Level 8 run,
with no change to the app. Writes output/edop/whgmodal/wo07a/loci.json and prints each case.
Usage: python -m scripts.edop.whgmodal.whgm_wo07a_loci
"""
import json
from pathlib import Path

from app.db.connection import db_connect
from scripts.edop.whg import locus, profile_request as R, wo04_fill
from scripts.edop.whgmodal import store_now as S

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / 'output/edop/whgmodal/wo06'
OUT = ROOT / 'output/edop/whgmodal/wo07a/loci.json'


class _Level8:
    """A connection whose SQL names Level 8 and the trial store in place of Level 6 and the store."""
    def __init__(self, conn):
        self.conn = conn

    def execute(self, sql, *a, **k):
        return self.conn.execute(sql.replace('public.basin06', 'public.basin08').replace('profile.flow', 'profile_trial8.flow'), *a, **k)


def case(conn, name, body, level):
    S.SCHEMA = 'profile' if level == 6 else 'profile_trial8'
    locus.SERVED_LEVEL = level
    sel = locus.select(body['points'])
    lon, lat = sel['medoid']
    with wo04_fill.locus_points(sel['distinct'] > 1):
        rec, _ = R.build_profile(conn, lat, lon, 6, name, profile_level=level)
    others = locus.other_basins(conn if level == 6 else _Level8(conn), sel, rec['hybas_id'])
    s6 = next(s['filled'] for s in rec['sections'] if s['id'] == 'S6')
    extra = locus.sentence(name, others)
    return dict(name=name, level=level, medoid_basin=int(rec['hybas_id']), points=len(body['points']),
                used=len(sel['used']), set_aside=[dict(p, reason=p.get('reason')) for p in sel['set_aside']],
                others=others, surroundings=s6 + (' ' + extra if extra else ''))


def main():
    conn = db_connect()
    rows = []
    for f in sorted(FIXTURES.glob('*_body.json')):
        name = f.stem.replace('_body', '').capitalize()
        for level in (6, 8):
            r = case(conn, name, json.loads(f.read_text()), level)
            rows.append(r)
            print(f"{name} L{level}: basin {r['medoid_basin']}; {r['used']} of {r['points']} used, {len(r['set_aside'])} set aside; "
                  f"others {[(o['hybas_id'], o['points'], o['relation']) for o in r['others']]}\n  {r['surroundings']}")
    locus.SERVED_LEVEL = 6
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rows, indent=1, default=str))


if __name__ == '__main__':
    main()
