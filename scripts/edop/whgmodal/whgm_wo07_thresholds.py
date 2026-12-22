"""whgm WO-07 item 5: what the rule thresholds in absolute units catch across the 30 places, at Level 6 and Level 8.

Writes output/edop/whgmodal/wo07/thresholds.csv (one row per place and level) and prints tallies.
Usage: python -m scripts.edop.whgmodal.whgm_wo07_thresholds
"""
import csv
from pathlib import Path

from app.db.connection import db_connect
from scripts.edop.whg import profile_request as R
from scripts.edop.whg import wo04_fill as W
from scripts.edop.whg import wo07_rivers, wo08_units
from scripts.edop.whgmodal import store_now as S

ROOT = Path(__file__).resolve().parents[3]
PLACES = ROOT / 'output/edop/whgmodal/wo07/places.csv'
OUT = ROOT / 'output/edop/whgmodal/wo07/thresholds.csv'

_cap = {}
_orig = W.build_facts


def _capture(*a, **k):
    _cap['F'] = F = _orig(*a, **k)
    return F


def row(conn, p, level):
    S.SCHEMA = 'profile' if level == 6 else 'profile_trial8'
    rec, _ = R.build_profile(conn, float(p['lat']), float(p['lon']), 6, p['name'] or None, profile_level=level)
    F, U = _cap['F'], rec['units']
    cls, pr, ar, tr = W.provenance(F)
    own = F.get('pt_eco_id')
    shares = sorted((v for e, n, v in (F.get('eco_shares') or [])), reverse=True)
    note = lambda k: (U.get(k) or {}).get('note') or ''
    text = lambda k: (U.get(k) or {}).get('text') if (U.get(k) or {}).get('ok') else ''
    return dict(place=p['name'] or p['group'], level=level, sub_area=round(F['sub_area'] or 0, 1),
                up_area=round(F['up_area'] or 0, 1), small=(F['up_area'] or 0) < 500,
                dist_sink=W.val(F, 'dist_sink'), coast_flag=W.val(F, 'coast_flag'), provenance=cls,
                precip_ratio=pr and round(pr, 2), aridity_ratio=ar and round(ar, 2),
                eco_ge10=sum(v >= wo08_units.OTHER_ECO_SHARE for v in shares[1:]),
                eco_5to10=sum(0.05 <= v < wo08_units.OTHER_ECO_SHARE for v in shares[1:]),
                s1_4=bool(text('S1.4')), s3_1=note('S3.1')[:90], s3_1_text=text('S3.1'),
                s7_2=bool(text('S7.2')), s7_3=bool(text('S7.3')))


def main():
    W.build_facts = R.W.build_facts = _capture
    conn = db_connect()
    rows = [row(conn, p, lv) for p in csv.DictReader(PLACES.open()) for lv in (6, 8)]
    with OUT.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for lv in (6, 8):
        r = [x for x in rows if x['level'] == lv]
        tier = lambda x: x['s3_1'].split(':')[0] if x['s3_1'] else 'none'
        print(f"L{lv}: small upstream {sum(x['small'] for x in r)}; provenance "
              f"{ {c: sum(x['provenance'] == c for x in r) for c in sorted({x['provenance'] for x in r})} }; "
              f"S1.4 {sum(x['s1_4'] for x in r)} (5-10%: {sum(x['eco_5to10'] > 0 for x in r)}); "
              f"S3.1 { {t: sum(tier(x) == t for x in r) for t in sorted({tier(x) for x in r})} }; "
              f"S7.2 {sum(x['s7_2'] for x in r)}, S7.3 {sum(x['s7_3'] for x in r)}")
    print(OUT)


if __name__ == '__main__':
    main()
