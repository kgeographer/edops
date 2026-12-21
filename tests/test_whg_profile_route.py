"""
test_whg_profile_route.py
-------------------------
GET /api/profile with lat and lon (WO-02, WO-03 of the whgmodal phase): a profile generated at request time. For the ten sample
places the text must match the stored records word for word (river sentences from the live lookup). Also: a Level 8 request
gets its Level 6 parent, a moved point says so, open water is a 404 with a reason, the name-free text, the river setting and
a failing river lookup, explain, the unit scopes, the stored-record mode the pages use (covered in
tests/dashboard/test_profile_endpoint.py) and the hidden hybas_id parameter. Needs the local database.
"""
import json
import logging
import time
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.db import signature
from app.main import app
from app.settings import settings
from scripts.edop.whg import wo07_rivers as RV

DIR = Path(__file__).resolve().parents[1] / "app" / "static" / "profiles"
STORED = {p["slug"]: json.loads((DIR / f"{p['slug']}.json").read_text()) for p in json.loads((DIR / "index.json").read_text())}
WITH_BASIN = sorted(s for s, r in STORED.items() if not r["no_basin"] and "locus" not in r)   # a locus record (POST) differs from GET by design
client = TestClient(app)


def _get(**p):
    return client.get("/api/profile", params=dict(p, src="ui_aux"))


@pytest.mark.parametrize("slug", WITH_BASIN)
def test_a_sample_place_matches_its_stored_profile(slug, monkeypatch):
    rec = STORED[slug]
    # the point elevation the record was built with: the two live services disagree by a few metres (Timbuktu 272 and 270)
    metres = float(rec["units"]["S1.1b"]["text"].replace(",", ""))
    monkeypatch.setattr(signature, "get_elevation_point", lambda lat, lon: dict(elev_point=metres, elev_source="opentopodata"))
    r = _get(lat=rec["lat"], lon=rec["lon"], level=6, name=rec["place"], explain="true")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["hybas_id"] == rec["hybas_id"] and body["level_served"] == 6
    assert {s["id"]: s["text"] for s in body["sections"]} == {s["id"]: s["filled"] for s in rec["sections"]}
    assert {u["id"]: u["text"] for u in body["units"]} == {k: v["text"].replace("{name}", rec["place"]) for k, v in rec["units"].items() if v["ok"] and v["text"]}
    # the text must match; the version may have advanced by lines that add wording without changing any existing line (v24)
    assert body["template_version"] >= rec["template_version"] and body["generated"]


def test_a_place_in_no_basin_is_a_404_with_a_reason():
    rec = STORED["tristan-da-cunha"]
    r = _get(lat=rec["lat"], lon=rec["lon"], level=6, name=rec["place"])
    assert r.status_code == 404 and r.json()["reason"] == "no_basin_nearby"
    sea = _get(lat=0.0, lon=-30.0, level=6)
    assert sea.status_code == 404 and sea.json()["reason"] == "no_basin_nearby" and sea.json()["nearest_basin_km"] > 5


def test_a_level_8_request_gets_its_level_8_basin():
    rec = STORED["tbilisi"]
    r8 = _get(lat=rec["lat"], lon=rec["lon"], level=8, name="Tbilisi").json()
    r6 = _get(lat=rec["lat"], lon=rec["lon"], name="Tbilisi").json()
    assert r8["level_requested"] == r8["level_served"] == 8 and r8["hybas_id"] == 2080616700 and not r8["store_fallback"]
    assert r6["level_requested"] == r6["level_served"] == 6 and r6["hybas_id"] == rec["hybas_id"]
    assert "level_note" not in r8 and "level_note" not in r6
    assert {s["id"]: s["text"] for s in r8["sections"]} != {s["id"]: s["text"] for s in r6["sections"]}


def test_a_level_8_basin_not_in_the_store_is_computed_live_and_says_so(monkeypatch):
    rec = STORED["tbilisi"]
    stored = _get(lat=rec["lat"], lon=rec["lon"], level=8, name="Tbilisi").json()
    monkeypatch.setattr(settings, "EDOPS_PROFILE_STORE", False)
    live = _get(lat=rec["lat"], lon=rec["lon"], level=8, name="Tbilisi").json()
    assert live["store_fallback"] and live["store_built"] is None and live["hybas_id"] == stored["hybas_id"]
    drop = ("Setting",)    # the point elevation is looked up anew
    assert [s["text"] for s in live["sections"] if s["title"] not in drop] == [s["text"] for s in stored["sections"] if s["title"] not in drop]


def test_a_point_just_off_the_coast_is_moved_and_says_so():
    r = _get(lat=50.772, lon=0.361, level=6, name="Pevensey Castle", explain="true")      # in the sea, a few km from the nearest basin
    assert r.status_code == 200
    moved = r.json()["point_moved"]
    assert 0 < moved["distance_m"] <= moved["max_m"] == 5000
    assert any(u["id"] == "S8.3" and "moved" in u["text"] for u in r.json()["units"])


def test_without_a_name_the_text_is_name_free():
    rec = STORED["tbilisi"]
    plain = _get(lat=rec["lat"], lon=rec["lon"], level=6, explain="true").json()
    named = _get(lat=rec["lat"], lon=rec["lon"], level=6, name="Tbilisi").json()
    assert plain["name_given"] is False and plain["place"] is None and named["name_given"] is True and named["place"] == "Tbilisi"
    first = plain["sections"][0]["text"]
    assert first.startswith("This place sits at about") and named["sections"][0]["text"].startswith("Tbilisi sits at about")
    texts = [s["text"] for s in plain["sections"]] + [u["text"] for u in plain["units"]]
    assert not any("[place name]" in t or "{" in t for t in texts)


def test_a_name_free_river_sentence_says_the_place():
    rec = STORED["timbuktu"]       # a sample place with a river sentence
    units = {u["id"]: u["text"] for u in _get(lat=rec["lat"], lon=rec["lon"], level=6, explain="true").json()["units"]}
    assert "S3.1" in units and ("The place " in units["S3.1"] or "from the place" in units["S3.1"]) and "Timbuktu" not in units["S3.1"]


def test_explain_adds_the_working_and_only_then():
    rec = STORED["tbilisi"]
    assert "explain" not in _get(lat=rec["lat"], lon=rec["lon"], level=6).json()
    ex = _get(lat=rec["lat"], lon=rec["lon"], level=6, explain="true").json()["explain"]
    assert {"provenance", "notes", "template", "units"} <= set(ex) and ex["template"]


def test_each_unit_carries_the_scope_it_speaks_for():
    units = _get(level=6, explain="true", name="Cologne", **COLOGNE).json()["units"]
    scopes = {u["id"]: u["scope"] for u in units}
    assert set(scopes.values()) == {"point", "basin", "neighbours", "note"} and scopes["S8.osm"] == "note"
    rec = STORED["tbilisi"]
    tb = _get(lat=rec["lat"], lon=rec["lon"], level=6, explain="true").json()["units"]
    assert {u["id"]: u["scope"] for u in tb}["S1.2c"] == "basin"


def test_explain_gives_the_same_scope_for_a_unit_as_the_unit_list():
    body = _get(level=6, explain="true", name="Cologne", **COLOGNE).json()
    trace = body["explain"]["units"]
    assert all(trace[u["id"]]["scope"] == u["scope"] for u in body["units"])
    assert trace["S1.2c"]["scope"] == "basin" and trace["S8.osm"]["scope"] == "note" and trace["S6.2"]["scope"] == "neighbours"


@pytest.mark.parametrize("slug", WITH_BASIN)
def test_each_section_carries_its_scope(slug):
    rec = STORED[slug]
    want = {"S1": "point", "S2": "basin", "S3": "basin", "S4": "basin", "S5": "basin", "S6": "neighbours", "S7": "basin", "S8": "note"}
    sections = _get(lat=rec["lat"], lon=rec["lon"], level=6).json()["sections"]
    assert sections and all(s["scope"] == want[s["id"]] for s in sections)


def test_the_default_response_has_no_units_and_says_the_text_is_generated():
    rec = STORED["tbilisi"]
    body = _get(lat=rec["lat"], lon=rec["lon"], level=6).json()
    assert "units" not in body and "explain" not in body
    assert body["generated_text"] is True and body["generated_by"] == "edops-rules"
    assert body["citation"] == (f"EDOPS: Environmental Dimensions of Place Service, {settings.EDOPS_VERSION_LABEL} ({body['generated'][:4]}). "
                                f"Computing Place. {settings.EDOPS_PUBLIC_URL}. Environmental profile generated {body['generated'][:10]}, "
                                f"templates v{body['template_version']}.")


def test_the_citation_takes_the_version_label_and_site_address_from_settings(monkeypatch):
    monkeypatch.setattr(settings, "EDOPS_VERSION_LABEL", "v9 test")
    monkeypatch.setattr(settings, "EDOPS_PUBLIC_URL", "https://example.org")
    rec = STORED["tbilisi"]
    citation = _get(lat=rec["lat"], lon=rec["lon"], level=6).json()["citation"]
    assert ", v9 test (" in citation and "Computing Place. https://example.org. " in citation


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


COLOGNE = dict(lat=50.9375, lon=6.9603)      # on the Rhine: a named river that passes the OpenStreetMap check


def _units(**p):
    r = _get(level=6, explain="true", **p)
    assert r.status_code == 200, r.text
    return {u["id"]: u["text"] for u in r.json()["units"]}


def test_a_riverside_place_outside_the_samples_has_a_river_sentence_and_the_credit():
    units = _units(**COLOGNE, name="Cologne")
    assert units["S3.1"] == "Cologne is on the Rhine." and "OpenStreetMap" in units["S8.osm"]
    assert not any("{" in t for t in units.values())          # a unit that opens with the place has its name filled in
    assert _units(**COLOGNE)["S3.1"] == "The place is on the Rhine."


def test_the_river_setting_switches_river_sentences_off(monkeypatch):
    monkeypatch.setattr(settings, "EDOPS_PROFILE_RIVERS", False)
    units = _units(**COLOGNE, name="Cologne")
    assert not {"S3.1", "S3.3", "S8.osm"} & set(units) and "S1.2a" in units


def test_a_failing_river_lookup_leaves_the_profile_without_river_sentences(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("no such table: gaz.rivers")
    monkeypatch.setattr(RV, "point_row", boom)
    units = _units(**COLOGNE, name="Cologne")
    assert not {"S3.1", "S3.3", "S8.osm"} & set(units) and "S1.2a" in units


def test_a_river_lookup_past_its_time_limit_is_logged_and_not_credited(monkeypatch, caplog):
    monkeypatch.setattr(settings, "EDOPS_PROFILE_RIVERS_TIMEOUT_MS", 1)
    r = _get(level=6, explain="true", name="Cologne", **COLOGNE)
    body = r.json()
    assert not {"S3.1", "S3.3", "S8.osm"} & {u["id"] for u in body["units"]} and body["sections"]
    assert "hydrorivers_v1" not in {s["id"] for s in body["sources"]["used"]}
    assert [(s["id"], s["reason"]) for s in body["sources"]["not_applied"]] == [("hydrorivers_v1", "timeout")]
    assert r.headers["x-accel-expires"] == "300" and r.headers["cache-control"] == "max-age=300"
    assert "river lookup passed 1 ms" in caplog.text


def test_the_time_limit_stops_a_slow_statement_and_does_not_outlive_the_lookup(monkeypatch):
    from app.db.connection import db_connect
    from scripts.edop.whg import profile_request as PR
    with db_connect() as conn:
        before = conn.execute("SHOW statement_timeout").fetchone()[0]
        monkeypatch.setattr(RV, "point_row", lambda c, *a: c.execute("SELECT 1").fetchone())
        assert PR._LiveRivers(conn, 0, 0).get(None) == (1,)
        assert conn.execute("SHOW statement_timeout").fetchone()[0] == before
        monkeypatch.setattr(settings, "EDOPS_PROFILE_RIVERS_TIMEOUT_MS", 100)
        monkeypatch.setattr(RV, "point_row", lambda c, *a: c.execute("SELECT pg_sleep(5)").fetchone())
        t = time.monotonic()
        assert PR._LiveRivers(conn, 0, 0).get(None) is None and time.monotonic() - t < 2
        assert conn.execute("SHOW statement_timeout").fetchone()[0] == before


@pytest.mark.parametrize("wait_s, timed_out", [(0.1, True), (0, False)])
def test_an_internal_error_is_a_timeout_only_past_the_deadline(monkeypatch, wait_s, timed_out):
    """A cancel that lands inside a GEOS calculation raises InternalError, not QueryCanceled."""
    from app.db.connection import db_connect
    from scripts.edop.whg import profile_request as PR

    def interrupted(*a):
        time.sleep(wait_s)
        raise psycopg.errors.InternalError_("lwgeom_intersection_prec: GEOS Error: InterruptedException: Interrupted!")
    monkeypatch.setattr(settings, "EDOPS_PROFILE_RIVERS_TIMEOUT_MS", 50)
    monkeypatch.setattr(RV, "point_row", interrupted)
    with db_connect() as conn:
        rivers = PR._LiveRivers(conn, 0, 0)
        assert rivers.get(None) is None and rivers.timed_out is timed_out


def test_a_profile_with_its_rivers_looked_up_sets_no_short_cache_lifetime():
    r = _get(level=6, name="Cologne", **COLOGNE)
    assert r.json()["sources"]["not_applied"] == [] and "x-accel-expires" not in r.headers


def test_the_river_tables_are_loaded_at_start_and_not_when_rivers_are_off(monkeypatch):
    for on in (True, False):
        monkeypatch.setattr(settings, "EDOPS_PROFILE_RIVERS", on)
        RV._NE.clear(), RV._OSM.clear(), RV._LABELS.clear()
        with TestClient(app):                # runs the app's start
            assert [bool(RV._NE), bool(RV._OSM), bool(RV._LABELS)] == [on] * 3


def test_a_river_table_that_cannot_be_read_at_start_is_logged_and_the_rest_load(monkeypatch, caplog):
    def boom():
        raise RuntimeError("no such table: gaz.ne_rivers_10m")
    monkeypatch.setattr(RV, "_ne", boom)
    RV._OSM.clear()
    RV.load_lookup_tables(logging.getLogger("test"))
    assert "could not load the Natural Earth river lines" in caplog.text and RV._OSM


def _sources(**p):
    body = client.get("/api/profile", params=dict(level=6, src="ui_aux", **p)).json()
    assert body["sources"]["not_applied"] == []
    return {s["id"]: s for s in body["sources"]["used"]}


def test_the_200_lists_every_source_it_drew_on_with_citation_and_licence():
    used = _sources(**COLOGNE, name="Cologne")
    assert {"basinatlas_v1", "resolve_ecoregions_2017", "hydrorivers_v1", "natural_earth_10m", "openstreetmap", "wikidata", "oneearth"} <= set(used)
    assert used["openstreetmap"]["licence"] == "ODbL 1.0" and "OpenStreetMap contributors" in used["openstreetmap"]["citation"]
    assert all(s["name"] and (s["citation"] or s["licence"]) for s in used.values())
    assert {"opentopodata_mapzen", "open_meteo_elevation"} & set(used)          # the elevation service that answered
    assert used["oneearth"]["note"] == "linked only"


def test_sources_that_did_not_contribute_are_left_out(monkeypatch):
    monkeypatch.setattr(settings, "EDOPS_PROFILE_RIVERS", False)
    rec = STORED["santa-fe"]                                                    # inland: its basin does not touch the sea
    used = _sources(lat=rec["lat"], lon=rec["lon"], name="Santa Fe")            # and rivers off
    assert not {"hydrorivers_v1", "openstreetmap", "wikidata", "natural_earth_10m"} & set(used)
    assert {"basinatlas_v1", "resolve_ecoregions_2017"} <= set(used)


def test_a_coast_statement_credits_natural_earth():
    used = _sources(lat=31.2001, lon=29.9187, name="Alexandria")                 # a coastal basin
    assert "natural_earth_10m" in used


def test_the_signature_link_points_at_the_site_the_setting_names(monkeypatch):
    rec = STORED["tbilisi"]
    p = dict(lat=rec["lat"], lon=rec["lon"], level=6, name="Tbilisi")
    assert _get(**p).json()["links"]["signature"].startswith("https://edops.computingplace.org/api/signature?scope=basin")
    monkeypatch.setattr(settings, "EDOPS_PUBLIC_URL", "https://edopsv1a.computingplace.org")
    assert _get(**p).json()["links"]["signature"].startswith("https://edopsv1a.computingplace.org/api/signature?scope=basin")


def test_a_water_bodies_basin_with_few_lakes_names_no_rock():
    """Templates v28 (whgm WO-08): GLiM "Water Bodies" as the main lithology but 0.6% lakes (Alexandria's Level 8 basin)."""
    s4 = next(s["text"] for s in _get(lat=31.2, lon=29.92, level=8, name="Alexandria").json()["sections"] if s["id"] == "S4")
    assert "No rock type is mapped for most of the basin." in s4 and "underlying rock" not in s4 and "open water" not in s4


def test_a_water_bodies_basin_mostly_under_lakes_says_open_water():
    """Templates v28: Level 8 basin 1080349680 on Lake Nasser, 62.8% lakes."""
    d = _get(lat=23.0155, lon=32.8957, level=8).json()
    s4 = next(s["text"] for s in d["sections"] if s["id"] == "S4")
    assert d["hybas_id"] == 1080349680 and "Much of the basin is open water, with no rock mapped beneath it." in s4 and "underlying rock" not in s4


def test_a_large_catchment_ratio_has_a_thousands_separator():
    """Templates v28 (whgm WO-08): Koblenz's Level 8 basin, 34 km², under a catchment 3,204 times its size."""
    s3 = next(s["text"] for s in _get(lat=50.353328, lon=7.594395, level=8, name="Koblenz").json()["sections"] if s["id"] == "S3")
    assert "3,204 times the size of the local basin" in s3


def test_swagger_shows_real_level_8_examples_for_get_and_post():
    """whgm WO-08a item 4: real responses, not "string"; rebuild them with whgm_wo08a_swagger_examples.py if this fails."""
    p = app.openapi()["paths"]["/api/profile"]
    for m, hid in (("get", 2080616700), ("post", 2080420340)):
        (ex,) = p[m]["responses"]["200"]["content"]["application/json"]["examples"].values()
        v = ex["value"]
        assert v["hybas_id"] == hid and v["level_requested"] == v["level_served"] == 8 and v["name_given"] is False
        assert v["sections"][0]["text"].startswith("This place sits")
    got = client.get("/api/profile", params=dict(lat=41.72, lon=44.79, level=8)).json()
    (ex,) = p["get"]["responses"]["200"]["content"]["application/json"]["examples"].values()
    assert got["template_version"] == ex["value"]["template_version"] and [s["id"] for s in got["sections"]] == [s["id"] for s in ex["value"]["sections"]]


def test_khartoum_names_the_blue_nile_at_level_8():
    """whgm WO-08a: its OpenStreetMap line (Q882739) came with the 878; needs gaz.osm_river_lines as loaded in WO-08a."""
    d = client.get("/api/profile", params=dict(lat=15.5007, lon=32.5599, level=8)).json()
    s3 = next(s for s in d["sections"] if s["id"] == "S3")["text"]
    assert "The place is about 7 km from the Blue Nile." in s3


def _s3(lat, lon):
    d = client.get("/api/profile", params=dict(lat=lat, lon=lon, level=8)).json()
    return next(s for s in d["sections"] if s["id"] == "S3")["text"]


def test_evesham_keeps_its_river_and_names_the_severn():
    """whgm WO-08b: a nearer unnamed river (the Avon) is kept beside the farther named one."""
    assert _s3(52.0919, -1.9466).startswith("The place is on a river, and about 18 km from the River Severn.")


def test_varanasi_keeps_a_different_nearer_river_before_the_ganges():
    """whgm WO-08b: the near reach is 5.3 km from the Ganges' OpenStreetMap line, so a different river."""
    assert _s3(25.3176, 82.9739).startswith("A river runs about 2 km from the place, which is about 4 km from the Ganges.")


def test_a_side_channel_of_the_named_river_is_not_a_second_river():
    """whgm WO-08b: Nevinnomyssk's nearer reach lies 0.1 km from the Kuban's line; the Kuban is named once."""
    s = _s3(44.6333, 41.9333)
    assert s.startswith("The place is on the Kuban.") and "a river" not in s
