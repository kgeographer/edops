"""LBDA on the public basin route, /api/signature?scope=basin (whgmodal WO-02 item 3), against the local database: the same
numbers as the engine's single-basin rows, the instrumental flag, the early-gap note and the clipped span in `sources`, a place
outside the contiguous United States, flat mode and Level 08."""
import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = pytest.mark.lbda

CHACO, SANTA_FE, CAHOKIA, TIMBUKTU = (36.06, -107.96), (35.69, -105.94), (38.65, -90.06), (16.8167, -2.9833)
client = TestClient(app)


def _sig(place, a, b, level=6, **kw):
    r = client.get("/api/signature", params=dict(scope="basin", level=level, bands="ABCET", lat=place[0], lon=place[1],
                                                 from_year=a, to_year=b, src="ui_aux", **kw))
    assert r.status_code == 200, r.text
    return r.json()


def _entry(body, key="used"):
    return next((x for x in body["sources"][key] if x["id"] == "lbda_v3"), None)


def test_chaco_canyon_returns_lbda_with_the_engines_numbers():
    body = _sig(CHACO, 1100, 1110)
    b = body["signature_bands"]["T"]["lbda_pmdi"]
    assert b["status"] == "ok" and b["coverage"] == pytest.approx(1.0) and b["n_cells"] >= 1
    assert [s["year"] for s in b["series"]] == list(range(1100, 1111))
    assert b["min"] <= b["mean"] <= b["max"] and b["caveat"]
    rows = [x for x in client.get("/api/areas", params=dict(scope="single_basin", level=6, bands="ABCET", lat=CHACO[0], lon=CHACO[1],
                                                           from_year=1100, to_year=1110, src="ui_aux")).json()["rows"]
            if x["variable"] == "lbda_pmdi"]
    assert len(rows) == len(b["series"])
    assert all(abs(x["representative_raw"] - s["pmdi"]) < 1e-3 for x, s in zip(rows, b["series"]))
    assert _entry(body) is not None and _entry(body, "not_applied") is None


def test_instrumental_years_are_flagged():
    series = _sig(CHACO, 1895, 1905)["signature_bands"]["T"]["lbda_pmdi"]["series"]
    assert all(s.get("instrumental") is True for s in series if s["year"] >= 1900)
    assert not any(s.get("instrumental") for s in series if s["year"] < 1900)


def test_early_years_that_cover_less_are_named_in_sources():
    body = _sig(SANTA_FE, 150, 300)
    assert _entry(body)["note"].startswith("early years cover less of the area: 150-209")


def test_a_span_before_the_data_is_clipped_and_sources_says_so():
    body = _sig(CAHOKIA, 0, 1500)       # the eastern United States has no cells in the early centuries
    returned = _entry(body)["years"]
    years = [s["year"] for s in body["signature_bands"]["T"]["lbda_pmdi"]["series"]]
    assert returned["requested"] == [0, 1500] and returned["returned"][0] > 0 and returned["returned"][1] == 1500
    assert years[0] == returned["returned"][0] and years[-1] == 1500


def test_a_place_outside_the_united_states_is_not_applied():
    body = _sig(TIMBUKTU, 1100, 1110)
    assert body["signature_bands"]["T"]["lbda_pmdi"] == {"status": "not_applied", "reason": "outside_footprint"}
    assert _entry(body, "not_applied")["reason"] == "outside_footprint" and _entry(body) is None


def test_flat_mode_has_it_under_temporal_and_level_8_works():
    assert "lbda_pmdi" in _sig(CHACO, 1100, 1105, flat="true")["temporal"]
    b8 = _sig(CHACO, 1100, 1105, level=8)["signature_bands"]["T"]["lbda_pmdi"]
    assert b8["status"] in ("ok", "low_coverage") and len(b8["series"]) == 6
