"""whgm WO-04 item 3: the profile route reading the store (schema `profile`), and the live fallback. Needs the built store."""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.db import signature
from app.db.connection import db_connect
from app.main import app
from app.settings import settings
from scripts.edop.whgmodal import store_now

client = TestClient(app)
TBILISI = dict(lat=41.72, lon=44.79)
PLACES = [TBILISI, dict(lat=50.9375, lon=6.9603), dict(lat=50.772, lon=0.361), dict(lat=-13.53, lon=-71.97)]


@pytest.fixture(autouse=True)
def fixed_elevation_and_unhurried_rivers(monkeypatch):
    monkeypatch.setattr(signature, "get_elevation_point", lambda lat, lon: dict(elev_point=400.0, elev_source="opentopodata"))
    monkeypatch.setattr(settings, "EDOPS_PROFILE_RIVERS_TIMEOUT_MS", 60000)
    monkeypatch.setattr(settings, "EDOPS_PROFILE_STORE", True)


def profile(**params):
    r = client.get("/api/profile", params=dict(params, explain=True))
    assert r.status_code == 200
    out = r.json()
    for k in ("generated", "citation"):
        out.pop(k)
    return out


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("level", [6, 8])
def test_the_store_gives_the_same_profile_as_computing_live(place, level, monkeypatch):
    stored = profile(**place, level=level)
    monkeypatch.setattr(settings, "EDOPS_PROFILE_STORE", False)
    live = profile(**place, level=level)
    assert stored.pop("store_fallback") is False and live.pop("store_fallback") is True
    assert date.fromisoformat(stored.pop("store_built")) and live.pop("store_built") is None
    assert stored == live


def test_a_stored_basin_is_not_computed_live(monkeypatch):
    from scripts.edop.whg import profile_request as PR
    boom = lambda *a, **k: pytest.fail("the live path ran")
    monkeypatch.setattr(PR, "fetch_in_process", boom)
    monkeypatch.setattr(PR, "request_tables", boom)
    assert profile(**TBILISI)["store_fallback"] is False


def test_a_basin_missing_from_the_store_is_computed_live_and_the_response_says_so(monkeypatch):
    stored = profile(**TBILISI)
    monkeypatch.setattr(store_now, "load", lambda conn, hid: None)
    live = profile(**TBILISI)
    assert live.pop("store_fallback") is True and live.pop("store_built") is None
    assert stored.pop("store_fallback") is False and stored.pop("store_built")
    assert live == stored


def test_a_basin_or_a_store_that_is_not_there_gives_nothing(monkeypatch):
    with db_connect() as conn:
        assert store_now.load(conn, 1) is None
        monkeypatch.setattr(store_now, "FACTS", ("no_such_column",))
        assert store_now.load(conn, 1) is None
        assert conn.execute("SELECT 1").fetchone()[0] == 1      # the connection is still usable


def test_the_stored_river_order_matches_the_live_query():
    from scripts.edop.whg import wo07_rivers as RV
    with db_connect() as conn:
        for (hid,) in conn.execute("SELECT hybas_id FROM profile.basin_facts WHERE level = 6 ORDER BY md5(hybas_id::text) LIMIT 20").fetchall():
            assert store_now.own_river_order(conn, hid) == RV.own_order(conn, hid)
