"""whgm WO-04 item 4: point elevations saved in profile.point_elevation. No outside call is made."""
import logging
from urllib.error import URLError

import pytest

from app.db import connection, signature as S

POINT = (0.123456, -150.654321)          # open ocean: no real request is ever for it
ANSWER = dict(elev_point=12.0, elev_source="opentopodata", elev_dataset="mapzen", elev_resolution_m=30)


def _forget():
    S._ELEV_CACHE.clear()


def _delete():
    with connection.db_connect() as conn:
        conn.execute("DELETE FROM profile.point_elevation WHERE lat = 0.12346 AND lon = -150.65432")


@pytest.fixture(autouse=True)
def clean():
    _forget(), _delete()
    yield
    _forget(), _delete()


def _services(monkeypatch, primary, fallback=None):
    calls = []

    def answer(name, val):
        def f(lat, lon):
            calls.append(name)
            if val is None:
                raise URLError("down")
            return dict(val)
        return f
    monkeypatch.setattr(S, "_elev_opentopodata_mapzen", answer("primary", primary))
    monkeypatch.setattr(S, "_elev_open_meteo", answer("fallback", fallback))
    return calls


def test_a_repeat_request_after_a_restart_calls_no_service(monkeypatch):
    calls = _services(monkeypatch, ANSWER)
    assert S.get_elevation_point(*POINT) == ANSWER
    _forget()                                        # a restart, or another worker
    assert S.get_elevation_point(*POINT) == ANSWER
    assert calls == ["primary"]


def test_a_fallback_answer_is_saved_with_its_source(monkeypatch):
    other = dict(ANSWER, elev_source="open-meteo", elev_dataset="copernicus-dem-glo-90-2021", elev_resolution_m=90)
    _services(monkeypatch, None, other)
    S.get_elevation_point(*POINT)
    _forget()
    assert S._stored_get(*POINT) == other


def test_a_failure_is_neither_saved_nor_cached(monkeypatch):
    calls = _services(monkeypatch, None, None)
    assert S.get_elevation_point(*POINT)["elev_point"] is None
    assert S._stored_get(*POINT) is None and S._cache_get(*POINT) is None
    S.get_elevation_point(*POINT)
    assert calls == ["primary", "fallback"] * 2


def test_without_the_database_the_service_is_asked_and_it_is_logged(monkeypatch, caplog):
    import psycopg
    calls = _services(monkeypatch, ANSWER)

    def down(*a, **k):
        raise psycopg.OperationalError("no database")
    with monkeypatch.context() as m, caplog.at_level(logging.WARNING):
        m.setattr(connection, "db_connect", down)
        assert S.get_elevation_point(*POINT) == ANSWER
    assert calls == ["primary"] and "cannot be read" in caplog.text and "could not be saved" in caplog.text
