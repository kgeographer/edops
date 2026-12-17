"""
test_whg_locus.py
-----------------
POST /api/profile, several points for one place (whgmodal WO-06): duplicates dropped, the medoid, points over 5 km from it or
over the 10-point limit set aside, the other basins and their flow relation, the Surroundings sentence (template v26), the
`locus` block, one point the same as GET, request validation, and query logging for GET and POST. Fixtures are the WO-05 loci
(docs/edop/_v1/whgmodal/whgm_wo05_loci_fixture.json), unfiltered. Needs the local database, including schema `profile`.
"""
import json
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import query_log
from app.db import signature
from app.main import app
from scripts.edop.whg import locus, wo04_fill as W
from scripts.shared.db_utils import db_connect

FIXTURE = Path(__file__).resolve().parents[1] / "docs/edop/_v1/whgmodal/whgm_wo05_loci_fixture.json"
LOCI = {l["key"]: l for l in json.loads(FIXTURE.read_text())["loci"]}
client = TestClient(app)


def _points(key):
    return [[m["lon"], m["lat"]] for m in LOCI[key]["members"]]


@pytest.fixture(autouse=True)
def fixed_elevation_and_log(monkeypatch):
    """A fixed point elevation (the live services differ by a few metres), and query_log writes recorded, not written."""
    monkeypatch.setattr(signature, "get_elevation_point", lambda lat, lon: dict(elev_point=100.0, elev_source="opentopodata"))
    rows = []
    monkeypatch.setattr(query_log, "_write", rows.append)
    return rows


def _post(**body):
    return client.post("/api/profile", json=body)


def _s6(d):
    return next(s for s in d["sections"] if s["id"] == "S6")


# ---- item 2: distinct points and the medoid ----------------------------------------------------------------------------

def test_duplicates_are_dropped_and_points_sorted():
    assert locus.distinct_points([[2, 1], [1, 5], [2, 1], [1, 2]]) == [(1.0, 2.0), (1.0, 5.0), (2.0, 1.0)]


def test_the_medoid_is_the_point_with_least_total_distance():
    assert locus.medoid(locus.distinct_points([[7.0, 50.0], [7.01, 50.0], [7.1, 50.0]])) == (7.01, 50.0)


def test_a_tie_goes_to_the_first_in_sorted_order():
    assert locus.medoid(locus.distinct_points([[7.1, 50.0], [7.0, 50.0]])) == (7.0, 50.0)


# ---- item 3: points set aside -----------------------------------------------------------------------------------------

def test_points_over_5_km_from_the_medoid_are_set_aside():
    sel = locus.select(_points("khartoum"))
    assert [(a["lon"], a["lat"], a["reason"]) for a in sel["set_aside"]] == [(32.573898, 15.50383, "over 5 km from the medoid")]
    assert len(sel["used"]) == 5 and sel["used"][0]["km"] == 0.0


def test_at_most_10_points_are_used_the_nearest_to_the_medoid():
    pts = [[7.59 + 0.0042 * i, 50.35] for i in range(14)]          # 14 points about 0.3 km apart
    sel = locus.select(pts)
    assert len(sel["used"]) == 10
    assert {a["reason"] for a in sel["set_aside"]} == {"over the 10-point limit"} and len(sel["set_aside"]) == 4
    assert max(u["km"] for u in sel["used"]) <= min(a["km"] for a in sel["set_aside"])


# ---- item 4: other basins and their relation --------------------------------------------------------------------------

def test_koblenz_other_basin_and_its_relation():
    conn = db_connect()
    try:
        sel = locus.select(_points("koblenz"))
        others = locus.other_basins(conn, sel, 2060420340)
    finally:
        conn.close()
    assert others == [dict(hybas_id=2060420240, points=4, relation="same")]
    assert all("hybas_id" in u for u in sel["used"])


def test_a_point_with_no_basin_within_5_km_is_set_aside():
    sel = dict(used=[dict(lon=7.594395, lat=50.353328, km=0.0), dict(lon=-30.0, lat=0.0, km=1.0)], set_aside=[])
    conn = db_connect()
    try:
        others = locus.other_basins(conn, sel, 2060420340)
    finally:
        conn.close()
    assert others == [] and len(sel["used"]) == 1
    assert sel["set_aside"] == [dict(lon=-30.0, lat=0.0, km=1.0, reason="no basin within 5 km")]


def test_a_basin_that_does_not_meet_the_profiled_one_is_none():
    conn = db_connect()
    try:
        rel = locus.relations(conn, 2060420340, [2060019150])     # Porto's basin
    finally:
        conn.close()
    assert rel == {2060019150: "none"}


# ---- item 5: the sentence -----------------------------------------------------------------------------------------------

def test_the_templates_carry_the_locus_lines():
    assert W.templates()["version"] >= 26 and locus.KEYS <= set(W.templates()["text"])


def test_the_sentence_without_and_with_a_name():
    one = [dict(relation="same")]
    assert locus.sentence(None, one) == ("Some of the points given for the place lie in one of the basins around it, "
                                         "whose water meets this basin's farther downstream.")
    assert locus.sentence("Koblenz", one).startswith("Some of the points given for Koblenz lie")
    assert locus.sentence(None, []) is None


def test_the_sentence_lists_several_basins_and_basins_nearby():
    s = locus.sentence(None, [dict(relation="same"), dict(relation="up1"), dict(relation="none")])
    assert s == ("Some of the points given for the place lie in two of the basins around it: one whose water meets this "
                 "basin's farther downstream, and one which drains into this one. Others lie in another basin nearby.")
    assert locus.sentence(None, [dict(relation="none")]) == "Some of the points given for the place lie in another basin nearby."


# ---- items 1 and 6: the route -------------------------------------------------------------------------------------------

def test_koblenz_post_names_the_other_basin_and_reports_the_locus():
    r = _post(points=_points("koblenz"))
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["hybas_id"] == 2060420340
    s6 = _s6(d)
    sentence = locus.sentence(None, [dict(relation="same")])
    assert s6["text"].endswith(" " + sentence) and s6["runs"][-1] == {"t": " " + sentence}
    L = d["locus"]
    assert (L["points_received"], L["points_distinct"]) == (7, 7)
    assert L["medoid"] == dict(lon=7.594395, lat=50.353328, hybas_id=2060420340)
    assert L["points_set_aside"] == [] and len(L["points_used"]) == 7
    assert L["other_basins"] == [dict(hybas_id=2060420240, points=4, relation="same")]


def test_khartoum_post_sets_aside_the_boundary_point():
    d = _post(points=_points("khartoum")).json()
    assert d["hybas_id"] == 1060601190
    assert [a["reason"] for a in d["locus"]["points_set_aside"]] == ["over 5 km from the medoid"]
    assert d["locus"]["other_basins"] == [dict(hybas_id=1060601200, points=2, relation="same")]


def test_porto_post_has_no_locus_sentence():
    d = _post(points=_points("porto")).json()
    assert d["locus"]["other_basins"] == [] and "points given for" not in _s6(d)["text"]


def test_bangor_post_matches_its_get():
    lon, lat = _points("bangor")[0]
    g = client.get("/api/profile", params=dict(lat=lat, lon=lon, level=6)).json()
    p = _post(points=_points("bangor"), level=6).json()
    assert p["locus"]["points_received"] == 2 and p["locus"]["points_distinct"] == 1
    drop = ("locus", "generated", "citation")
    assert {k: v for k, v in p.items() if k not in drop} == {k: v for k, v in g.items() if k not in drop}


def test_a_level_8_post_is_served_from_level_6():
    d = _post(points=_points("koblenz"), level=8).json()
    assert d["level_requested"] == 8 and d["level_served"] == 6 and d["locus"]["medoid"]["hybas_id"] == d["hybas_id"]


@pytest.mark.parametrize("body", [
    dict(points=[]),
    dict(points=[[7.5, 95.0]]),
    dict(points=[[190.0, 50.0]]),
    dict(points=[[7.5, 50.0, 1.0]]),
    dict(points=[[7.5, 50.0]], level=7),
    dict(level=6),
])
def test_a_bad_body_is_refused(body):
    assert _post(**body).status_code == 422


# ---- item 1: query logging ----------------------------------------------------------------------------------------------

def test_post_is_logged_with_the_medoid(fixed_elevation_and_log):
    _post(points=_points("koblenz"), level=6)
    row = fixed_elevation_and_log[-1]
    assert row[0] == "/api/profile" and row[1] == "api" and (row[6], row[7], row[9]) == (50.353328, 7.594395, 6)


def test_get_is_logged_but_not_the_stored_record_mode(fixed_elevation_and_log):
    lon, lat = _points("bangor")[0]
    client.get("/api/profile", params=dict(lat=lat, lon=lon, level=6, name="Bangor"))
    for _ in range(40):                                  # the middleware writes from an executor thread
        if fixed_elevation_and_log:
            break
        time.sleep(0.05)
    assert [(r[0], r[3]) for r in fixed_elevation_and_log] == [("/api/profile", "Bangor")]
    fixed_elevation_and_log.clear()
    assert client.get("/api/profile", params=dict(level=6, hybas_id=2060616700)).status_code == 200   # Tbilisi's stored record
    time.sleep(0.5)
    assert fixed_elevation_and_log == []
