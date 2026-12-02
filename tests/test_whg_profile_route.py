"""
test_whg_profile_route.py
-------------------------
GET /api/profile with lat and lon (WO-02 of the whgmodal phase): a profile generated at request time. For the ten sample places
the text must match the stored records word for word, with the saved river files under output/ made unavailable (only the
tracked stopgap rows can supply river sentences). Also: a Level 8 request gets its Level 6 parent, a moved point says so, open
water is a 404 with a reason, the name placeholder, explain, the unit scopes, the stored-record mode the pages use (covered in
tests/dashboard/test_profile_endpoint.py) and the hidden hybas_id parameter. Needs the local database.
"""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from scripts.edop.whg import wo07_rivers as RV

DIR = Path(__file__).resolve().parents[1] / "app" / "static" / "profiles"
STORED = {p["slug"]: json.loads((DIR / f"{p['slug']}.json").read_text()) for p in json.loads((DIR / "index.json").read_text())}
WITH_BASIN = sorted(s for s, r in STORED.items() if not r["no_basin"])
client = TestClient(app)


@pytest.fixture
def stopgap_only(monkeypatch):
    """The saved river files under output/ are unavailable: only the tracked stopgap can give river sentences."""
    monkeypatch.setattr(RV, "RIVERS_CSV", DIR / "no_such_rivers.csv")
    monkeypatch.setattr(RV, "LABELS_CSV", DIR / "no_such_labels.csv")
    saved = dict(RV._LABELS)
    RV._LABELS.clear()
    yield
    RV._LABELS.clear()
    RV._LABELS.update(saved)


def _get(**p):
    return client.get("/api/profile", params=dict(p, src="ui_aux"))


@pytest.mark.parametrize("slug", WITH_BASIN)
def test_a_sample_place_matches_its_stored_profile(slug, stopgap_only):
    rec = STORED[slug]
    r = _get(lat=rec["lat"], lon=rec["lon"], level=6, name=rec["place"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["hybas_id"] == rec["hybas_id"] and body["level_served"] == 6
    assert {s["id"]: s["text"] for s in body["sections"]} == {s["id"]: s["filled"] for s in rec["sections"]}
    assert {u["id"]: u["text"] for u in body["units"]} == {k: v["text"] for k, v in rec["units"].items() if v["ok"] and v["text"]}
    assert body["template_version"] == rec["template_version"] and body["generated"]


def test_a_place_in_no_basin_is_a_404_with_a_reason():
    rec = STORED["tristan-da-cunha"]
    r = _get(lat=rec["lat"], lon=rec["lon"], level=6, name=rec["place"])
    assert r.status_code == 404 and r.json()["reason"] == "no_basin_nearby"
    sea = _get(lat=0.0, lon=-30.0, level=6)
    assert sea.status_code == 404 and sea.json()["reason"] == "no_basin_nearby" and sea.json()["nearest_basin_km"] > 5


def test_a_level_8_request_gets_the_level_6_parent():
    rec = STORED["tbilisi"]
    r8 = _get(lat=rec["lat"], lon=rec["lon"], level=8, name="Tbilisi").json()
    r6 = _get(lat=rec["lat"], lon=rec["lon"], level=6, name="Tbilisi").json()
    assert r8["level_requested"] == 8 and r8["level_served"] == 6 and "Level 6 parent" in r8["level_note"]
    assert r8["hybas_id"] == r6["hybas_id"] == rec["hybas_id"]
    assert "level_note" not in r6


def test_a_point_just_off_the_coast_is_moved_and_says_so():
    r = _get(lat=50.772, lon=0.361, level=6, name="Pevensey Castle")      # in the sea, a few km from the nearest basin
    assert r.status_code == 200
    moved = r.json()["point_moved"]
    assert 0 < moved["distance_m"] <= moved["max_m"] == 5000
    assert any(u["id"] == "S8.3" and "moved" in u["text"] for u in r.json()["units"])


def test_without_a_name_the_text_carries_a_marked_placeholder():
    rec = STORED["tbilisi"]
    plain = _get(lat=rec["lat"], lon=rec["lon"], level=6).json()
    named = _get(lat=rec["lat"], lon=rec["lon"], level=6, name="Tbilisi").json()
    assert plain["name_given"] is False and named["name_given"] is True
    assert "[place name]" in plain["sections"][0]["text"] and "[place name]" not in named["sections"][0]["text"]
    assert "Tbilisi" in named["sections"][0]["text"]


def test_explain_adds_the_working_and_only_then():
    rec = STORED["tbilisi"]
    assert "explain" not in _get(lat=rec["lat"], lon=rec["lon"], level=6).json()
    ex = _get(lat=rec["lat"], lon=rec["lon"], level=6, explain="true").json()["explain"]
    assert {"provenance", "notes", "template", "units"} <= set(ex) and ex["template"]


def test_each_unit_carries_the_scope_it_speaks_for():
    rec = STORED["timbuktu"]
    units = _get(lat=rec["lat"], lon=rec["lon"], level=6, name="Timbuktu").json()["units"]
    scopes = {u["scope"] for u in units}
    assert scopes <= {"point", "basin", "neighbours"} and {"point", "basin", "neighbours"} <= scopes


def test_bad_input_is_a_plain_error():
    assert _get(lat=10.0, level=6).status_code == 422
    assert _get(lat=10.0, lon=10.0, level=7).status_code == 400
    assert _get(lat=91, lon=10, level=6).status_code == 422


def test_the_stored_record_mode_is_unchanged_and_hybas_id_is_not_public():
    rec = STORED["timbuktu"]
    r = _get(level=6, hybas_id=rec["hybas_id"], lat=rec["lat"], lon=rec["lon"])
    assert r.status_code == 200 and r.json() == rec
    params = [p["name"] for p in client.get("/openapi.json").json()["paths"]["/api/profile"]["get"]["parameters"]]
    assert "hybas_id" not in params and {"lat", "lon", "level", "name", "explain"} <= set(params)


@pytest.mark.parametrize("path,extra", [("/api/profile", {}), ("/api/signature", {"scope": "basin"})])
def test_a_no_basin_404_carries_a_sources_block(path, extra):
    r = client.get(path, params=dict(lat=0.0, lon=-30.0, level=6, src="ui_aux", **extra))
    body = r.json()
    assert r.status_code == 404 and body["reason"] == "no_basin_nearby" and body["nearest_basin_km"] > 5
    assert [u["id"] for u in body["sources"]["used"]] == ["basinatlas_v1"] and body["sources"]["not_applied"] == []
    assert body["sources"]["used"][0]["citation"] and body["sources"]["used"][0]["licence"]
