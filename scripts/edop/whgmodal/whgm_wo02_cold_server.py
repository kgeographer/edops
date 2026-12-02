"""whgm WO-02, item 5: the first request to a freshly started server (as after a restart or a reload), against the later ones.

Starts the app with uvicorn on a spare port (not the running dev server), waits for /api/health, then times four requests:
the first profile request at a place, the same place again (the elevation cache is warm), and two other places. Also times the
start itself. The server is stopped at the end. Usage: python -m scripts.edop.whgmodal.whgm_wo02_cold_server
"""
import subprocess
import sys
import time
import urllib.parse
import urllib.request

PORT = 8768
BASE = f'http://127.0.0.1:{PORT}'
PLACES = [('Tbilisi', 41.72, 44.79), ('Tbilisi again', 41.72, 44.79), ('Lviv', 49.84, 24.03), ('Santa Fe', 35.69, -105.94)]


def get(path, **p):
    t0 = time.perf_counter()
    with urllib.request.urlopen(f'{BASE}{path}?{urllib.parse.urlencode(p)}', timeout=120) as r:
        r.read()
    return time.perf_counter() - t0


def main():
    t0 = time.perf_counter()
    proc = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app.main:app', '--port', str(PORT), '--log-level', 'warning'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        while True:
            try:
                get('/api/health')
                break
            except OSError:
                time.sleep(0.3)
                if proc.poll() is not None:
                    raise SystemExit('server did not start')
        print(f'server start to first health answer: {time.perf_counter() - t0:.1f}s')
        for name, lat, lon in PLACES:
            print(f'  profile {name:14s} {get("/api/profile", lat=lat, lon=lon, level=6, name=name, src="ui_aux"):6.2f}s')
        print(f'  signature (bands ABCDE, Level 8) at Lviv {get("/api/signature", scope="basin", lat=49.84, lon=24.03, level=8, src="ui_aux"):6.2f}s')
    finally:
        proc.terminate()
        proc.wait(timeout=20)


main()
