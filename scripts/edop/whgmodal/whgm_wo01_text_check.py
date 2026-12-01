"""whgm WO-01: the ten sample places' profiles built with pairs, flow and ring at request time (items 2b, 2c) against the same
profiles built from the saved tables, as the generator builds them. Compares every section's filled text and each unit's
text; prints the differences. The local server must be running.

Usage: python -m scripts.edop.whgmodal.whgm_wo01_text_check
"""
import pandas as pd

from scripts.edop.whg import wo03_common as C
from scripts.edop.whg import wo04_fill as W
from scripts.edop.whg import wo06_rings as R
from scripts.edop.whg import wo07_rivers as RV
from scripts.edop.whg import wo10_profiles as P
from scripts.edop.whgmodal.whgm_wo01_time_profile import now_tables
from scripts.shared.db_utils import db_connect


def record(name, lat, lon, conn, tables):
    pairs, flow, ring, rivers = tables
    F = W.build_facts(lat, lon, conn, pairs, flow, ring=ring, rivers=rivers)
    U = W.fill_units(F)
    return P.build_record(name, F, U, 'x'), U


def main():
    conn = db_connect()
    rivers = RV.load_table() if RV.RIVERS_CSV.exists() else None
    saved = (pd.read_csv(C.OUT / 'q1_pairs.csv', dtype={'tag': str}), pd.read_csv(C.OUT / 'q2_flow_pairs.csv', dtype={'tag': str}),
             R.load_table(), rivers)
    L, n_same = [], 0
    for name, (lat, lon) in C.PLACES.items():
        a, ua = record(name, lat, lon, conn, saved)
        b, ub = record(name, lat, lon, conn, now_tables(conn, lat, lon, rivers))
        sa = {s['id']: s['filled'] for s in a['sections']}
        sb = {s['id']: s['filled'] for s in b['sections']}
        units = sorted(u for u in set(ua) | set(ub) if (ua.get(u) or {}).get('text') != (ub.get(u) or {}).get('text'))
        same = sa == sb and not units
        n_same += same
        L.append(f'{name}: {"identical" if same else "DIFFERS"}' + ('' if same else f' | sections {sorted(k for k in set(sa) | set(sb) if sa.get(k) != sb.get(k))} | units {units}'))
        for u in units:
            L.append(f'    {u}\n      saved: {(ua.get(u) or {}).get("text")}\n      now:   {(ub.get(u) or {}).get("text")}')
    print(f'{n_same} of {len(C.PLACES)} places identical\n' + '\n'.join(L))


main()
