"""whgm WO-02, item 5: where the 13-15 s of the first request in a fresh process goes.

One check: in a fresh process, start the app (its startup, as a server would), then profile the first profile request
(profile_request.build_profile at a Level 06 place) and a second at another place, by cumulative time, and print the calls that
account for the difference. Usage: python -m scripts.edop.whgmodal.whgm_wo02_first_request
"""
import cProfile
import pstats
import time

from fastapi.testclient import TestClient

from scripts.edop.whg import profile_request as PR
from scripts.shared.db_utils import db_connect


def run(conn, lat, lon, name, top=14):
    pr = cProfile.Profile()
    t0 = time.perf_counter()
    pr.enable()
    PR.build_profile(conn, lat, lon, 6, name)
    pr.disable()
    total = time.perf_counter() - t0
    st = pstats.Stats(pr)
    rows = sorted(st.stats.items(), key=lambda kv: -kv[1][3])[:top]
    print(f'\n{name}: {total:.2f}s')
    for (fn, ln, nm), (cc, nc, tt, ct, _) in rows:
        print(f'  {ct:7.2f}s cumulative {tt:7.2f}s own  {nc:6d} calls  {fn.split("/")[-1]}:{ln} {nm}')


def main():
    from app.main import app
    with TestClient(app):
        conn = db_connect()
        run(conn, 41.72, 44.79, 'first request (Tbilisi)')
        run(conn, 49.84, 24.03, 'second request (Lviv)')


main()
