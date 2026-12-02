"""whgm WO-02, item 5, second step: does a request sent while a `--reload` server restarts wait for the restart?

Starts uvicorn --reload on a spare port, watching only a dummy folder under output/ (so no running server is touched), waits for
/api/health, times a profile request, then changes the dummy file and at once times /api/health (a request that costs nothing
once the server is up). Stops the server at the end. Usage: python -m scripts.edop.whgmodal.whgm_wo02_reload_wait
"""
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PORT = 8769
BASE = f'http://127.0.0.1:{PORT}'
WATCH = Path(__file__).resolve().parents[3] / 'output' / 'edop' / 'whgmodal' / 'wo02' / 'reloadwatch'


def timed_get(path):
    t0 = time.perf_counter()
    with urllib.request.urlopen(BASE + path, timeout=120) as r:
        r.read()
    return time.perf_counter() - t0


def main():
    WATCH.mkdir(parents=True, exist_ok=True)
    touch = WATCH / 'touch.py'
    touch.write_text('x = 0\n')
    proc = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app.main:app', '--port', str(PORT), '--reload', '--reload-dir', str(WATCH),
                             '--log-level', 'warning'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        t0 = time.perf_counter()
        while True:
            try:
                timed_get('/api/health')
                break
            except OSError:
                time.sleep(0.3)
        print(f'--reload server up after {time.perf_counter() - t0:.1f}s')
        print(f'health when idle: {timed_get("/api/health"):.3f}s')
        time.sleep(3)
        touch.write_text('x = 1\n')                       # a change in a watched .py file: the server restarts
        time.sleep(1.5)                                    # past the reloader's change delay: the restart has begun
        t = timed_get('/api/health')
        print(f'health requested 1.5 s after the file changed: {t:.1f}s')
        print(f'health afterwards: {timed_get("/api/health"):.3f}s')
    finally:
        os.killpg(proc.pid, signal.SIGTERM)
        proc.wait(timeout=30)


main()
