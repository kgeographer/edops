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
    assert others == [dict(hybas_id=2060420240, points=4, relation="same", same_next_basin=True)]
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
    assert W.templates()["version"] >= 27 and locus.KEYS <= set(W.templates()["text"])


def test_the_sentence_without_and_with_a_name():
    one = [dict(relation="same")]
    assert locus.sentence(None, one) == ("Some of the points given for the place lie in one of the basins around it, "
                                         "whose water meets this basin's farther downstream.")
    assert locus.sentence("Koblenz", one).startswith("Some of the points given for Koblenz lie")
    assert locus.sentence(None, []) is None
    assert locus.sentence(None, [dict(relation="same", same_next_basin=True)]).endswith(
        "whose water joins this basin's in the next basin downstream.")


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
    sentence = ("Some of the points given for the place lie in one of the basins around it, whose water joins this basin's "
                "in the next basin downstream.")
    assert s6["text"].endswith(" " + sentence) and s6["runs"][-1] == {"t": " " + sentence}
    L = d["locus"]
    assert (L["points_received"], L["points_distinct"]) == (7, 7)
    assert L["medoid"] == dict(lon=7.594395, lat=50.353328, hybas_id=2060420340)
    assert L["points_set_aside"] == [] and len(L["points_used"]) == 7
    assert L["other_basins"] == [dict(hybas_id=2060420240, points=4, relation="same", same_next_basin=True)]
    assert next(s for s in d["sections"] if s["id"] == "S8")["text"].endswith(
        "Elevation and distances are measured from the most central of the points given.")


def test_khartoum_post_sets_aside_the_boundary_point():
    d = _post(points=_points("khartoum")).json()
    assert d["hybas_id"] == 1060601190
    assert [a["reason"] for a in d["locus"]["points_set_aside"]] == ["over 5 km from the medoid"]
    assert d["locus"]["other_basins"] == [dict(hybas_id=1060601200, points=2, relation="same", same_next_basin=True)]


def test_porto_post_has_no_locus_sentence():
    d = _post(points=_points("porto")).json()
    assert d["locus"]["other_basins"] == [] and "points given for" not in _s6(d)["text"]


def test_one_distinct_point_keeps_the_point_given():
    s8 = next(s for s in _post(points=_points("bangor")).json()["sections"] if s["id"] == "S8")["text"]
    assert s8.endswith("Elevation and distances are measured from the point given.")


def test_bangor_post_matches_its_get():
    lon, lat = _points("bangor")[0]
    g = client.get("/api/profile", params=dict(lat=lat, lon=lon, level=6)).json()
    p = _post(points=_points("bangor"), level=6).json()
    assert p["locus"]["points_received"] == 2 and p["locus"]["points_distinct"] == 1
    drop = ("locus", "generated", "citation")
    assert {k: v for k, v in p.items() if k not in drop} == {k: v for k, v in g.items() if k not in drop}


@pytest.mark.parametrize("key, basin, used, set_aside, others", [
    ("koblenz", 2080420340, 7, 0, [(2080420240, 4, "same")]),
    ("khartoum", 1080601190, 5, 1, [(1080601200, 2, "same")]),     # one point over 5 km from the medoid
    ("porto", 2080019150, 5, 0, []),
    ("bangor", 2080050340, 1, 0, []),                               # two points, one distinct
])
def test_a_level_8_post_resolves_its_points_at_level_8(key, basin, used, set_aside, others):
    """whgm WO-08; the expected values are WO-07a's (and the alpha's, 19 Dec). No name, as WHG sends."""
    d = _post(points=_points(key), level=8).json()
    L = d["locus"]
    assert d["level_requested"] == d["level_served"] == 8 and d["hybas_id"] == L["medoid"]["hybas_id"] == basin
    assert (len(L["points_used"]), len(L["points_set_aside"])) == (used, set_aside)
    assert [(b["hybas_id"], b["points"], b["relation"]) for b in L["other_basins"]] == others
    assert all(str(p["hybas_id"])[1:3] == "08" for p in L["points_used"])   # the level is digits 2 and 3 of a HydroBASINS id
    assert ("points given for the place" in _s6(d)["text"]) == bool(others)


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


# ---- WO-06a item 3: the sentence in explain ------------------------------------------------------------------------------

def test_explain_carries_the_locus_sentence():
    d = _post(points=_points("koblenz"), explain=True).json()
    text = _s6(d)["text"].split("deepest water table. ", 1)[1]
    ids = [u["id"] for u in d["units"]]
    assert ids.index("S6.locus") == max(i for i, u in enumerate(ids) if u.startswith("S6."))
    assert next(u for u in d["units"] if u["id"] == "S6.locus") == dict(id="S6.locus", scope="neighbours", text=text)
    unit = d["explain"]["units"]["S6.locus"]
    assert unit["ok"] and unit["text"] == text and [l["key"] for l in unit["lines"]] == ["locus.one.noname"]
    assert unit["lines"][0]["parts"][0]["key"] == "locus.rel.same_next"
    assert d["explain"]["template"]["S6"][-1]["unit"] == "S6.locus"
    assert "S6.locus: 2060420240 (same, same next basin, 4 points)" in d["explain"]["notes"]


def test_without_explain_there_are_no_units():
    d = _post(points=_points("koblenz")).json()
    assert "units" not in d and "explain" not in d


# ---- WO-06a item 4: Koblenz among the stored samples ---------------------------------------------------------------------

def test_the_koblenz_record_shows_the_locus_in_text_and_template():
    d = Path(__file__).resolve().parents[1] / "app/static/profiles"
    assert any(p["slug"] == "koblenz" for p in json.loads((d / "index.json").read_text()))
    rec = json.loads((d / "koblenz.json").read_text())
    s6 = next(s for s in rec["sections"] if s["id"] == "S6")
    assert s6["filled"].endswith("whose water joins this basin's in the next basin downstream.")
    line = s6["template"][-1]
    assert line["unit"] == "S6.locus" and line["key"] == "locus.one" and line["parts"][0]["key"] == "locus.rel.same_next"
    assert rec["units"]["S6.locus"]["ok"] and rec["locus"]["other_basins"][0]["hybas_id"] == 2060420240
    assert next(s for s in rec["sections"] if s["id"] == "S8")["filled"].endswith("the most central of the points given.")
    assert json.loads((d / "response" / "koblenz.json").read_text())["locus"] == rec["locus"]


# ---- WO-06a item 5: a moved point that is not the medoid; relations without the store's rows ----------------------------

def test_a_used_point_moved_in_from_offshore_reports_it():
    inland, offshore = dict(lon=0.335, lat=50.80, km=0.0), dict(lon=0.361, lat=50.772, km=3.61)   # Pevensey: the sea, 2.5 km out
    sel = dict(used=[inland, offshore], set_aside=[])
    conn = db_connect()
    try:
        others = locus.other_basins(conn, sel, 2060053800)
    finally:
        conn.close()
    assert others == [] and sel["set_aside"] == []
    moved = sel["used"][1]["point_moved"]
    assert sel["used"][1]["hybas_id"] == 2060053800 and moved["hybas_id"] == 2060053800 and 0 < moved["distance_m"] <= 5000
    assert "point_moved" not in sel["used"][0]


class _NoStoreRows:
    """A connection whose profile.flow query finds nothing, so relations() computes the classes live."""
    def __init__(self, conn):
        self.conn = conn

    def execute(self, sql, *args):
        if "profile.flow" in sql:
            return self.conn.execute("SELECT 1 WHERE false")
        return self.conn.execute(sql, *args)


def test_relations_without_store_rows_match_the_store():
    conn = db_connect()
    try:
        stored = dict(conn.execute("SELECT nb_id, flow_class FROM profile.flow WHERE level = 6 AND hybas_id = 2060420340").fetchall())
        live = locus.relations(_NoStoreRows(conn), 2060420340, list(stored) + [2060019150])
    finally:
        conn.close()
    assert {c for c in stored.values()} >= {"dn1", "other", "same", "up1", "upN"}
    assert live == {**{int(k): v for k, v in stored.items()}, 2060019150: "none"}
