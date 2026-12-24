"""
test_live_alpha.py
------------------
Smoke tests against the deployed v1 alpha (EDOPS_SITE_MODE=v1alpha). Skipped unless EDOPS_ALPHA_URL is set. Run after each deploy:

    EDOPS_ALPHA_URL=https://edopsv1a.computingplace.org python -m pytest tests/test_live_alpha.py -v     (or ./smoke_alpha.sh)

A local run (to check the tests before a deploy) needs a server in alpha mode whose public address is itself, e.g.
    EDOPS_SITE_MODE=v1alpha EDOPS_PUBLIC_URL=http://127.0.0.1:8767 python -m uvicorn app.main:app --port 8767
    EDOPS_ALPHA_URL=http://127.0.0.1:8767 ./smoke_alpha.sh
(the two nginx checks are skipped on plain http).

Checks the alpha's own surface: the new pages, the alpha mode (banner, noindex, no analytics tag, 0.4 pages answering 404 with a
pointer), the API on the v1 code (signature_version 0.5, GEDA in Band T, LBDA on scope=basin, the profile route with and without
a name and with a river sentence, the 404 with sources), HTTPS and the /api/ cache. Does not depend on the local
database. Every request to a logged endpoint carries src=ui_aux, which the query log skips, so running this adds no rows to
public.query_log. (The 0.4 smoke test, test_live_server.py, asserts signature_version 0.4 and is for the live 0.4 site.)
"""
import os

import httpx
import pytest

BASE = os.getenv("EDOPS_ALPHA_URL", "").rstrip("/")
QUIET = {"src": "ui_aux"}                         # not written to the query log
TIMBUKTU = {"lat": 16.8167, "lon": -2.9833}
KYIV = {"lat": 50.4547, "lon": 30.5238}
CUSCO = {"lat": -13.5319, "lon": -71.9675}        # outside GEDA's footprint
PAGES = ["/edops", "/dashboard", "/using", "/explorer"]
EMBEDS = ["/using/societies", "/using/africa", "/using/pueblo", "/using/whg", "/using/northern-song",
          "/demonstrators", "/demonstrators/societies", "/demonstrators/africa"]   # the Using example pages and the Demonstrators
V04_PAGES = ["/sandbox", "/sandbox/explorer", "/workbench", "/polities", "/about"]
LIVE_V04 = "https://edops.computingplace.org"


@pytest.fixture(scope="module")
def alpha():
    if not BASE:
        pytest.skip("EDOPS_ALPHA_URL not set: skipping live alpha tests")
    with httpx.Client(base_url=BASE, timeout=30.0, follow_redirects=False) as client:
        yield client


def test_health(alpha):
    r = alpha.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


@pytest.mark.parametrize("path", PAGES + EMBEDS)
def test_new_pages_answer_200(alpha, path):
    assert alpha.get(path).status_code == 200


@pytest.mark.parametrize("path", ["/static/css/dashboard.css", "/static/js/edops_atlas.js", "/static/js/edops_permalink.js",
                                  "/static/profiles/index.json", "/favicon.ico"])
def test_static_files(alpha, path):
    assert alpha.get(path).status_code == 200


@pytest.mark.parametrize("path", PAGES)
def test_banner_and_live_v04_link(alpha, path):
    t = alpha.get(path).text
    assert "work in progress, not for citation" in t and f'href="{LIVE_V04}"' in t


@pytest.mark.parametrize("path", PAGES)
def test_no_analytics_tag(alpha, path):
    assert "googletagmanager" not in alpha.get(path).text


@pytest.mark.parametrize("path", V04_PAGES)
def test_0_4_pages_answer_404_with_a_pointer(alpha, path):
    r = alpha.get(path)
    assert r.status_code == 404 and "not part of the v1 alpha" in r.text and LIVE_V04 in r.text


def test_noindex_everywhere(alpha):
    assert alpha.get("/robots.txt").text.split() == ["User-agent:", "*", "Disallow:", "/"]
    for path in PAGES + ["/api/health"]:
        assert alpha.get(path).headers["x-robots-tag"] == "noindex, nofollow"


@pytest.mark.skipif(not BASE.startswith("https://"), reason="needs an https URL")
def test_http_redirects_to_https():
    r = httpx.get("http://" + BASE[len("https://"):] + "/edops", follow_redirects=False, timeout=30.0)
    assert r.status_code == 301 and r.headers["location"] == BASE + "/edops"


@pytest.mark.skipif(not BASE.startswith("https://"), reason="the cache header comes from nginx, which a local run has not")
def test_api_responses_pass_through_the_cache_layer(alpha):
    r = alpha.get("/api/health")
    assert r.headers["x-cache-status"] in ("MISS", "HIT", "UPDATING", "STALE", "BYPASS", "EXPIRED")


def test_signature_version_is_the_v1_code(alpha):
    r = alpha.get("/api/signature", params={**TIMBUKTU, "scope": "basin", "level": 6, "bands": "ABCE", **QUIET})
    assert r.status_code == 200 and r.json()["meta"]["signature_version"] == "0.5"


def test_band_t_serves_geda_inside_its_footprint(alpha):
    r = alpha.get("/api/areas", params={"scope": "single_basin", **KYIV, "level": 6, "bands": "T", "from_year": 1300, "to_year": 1400, **QUIET})
    assert r.status_code == 200
    d = r.json()
    assert "geda_scpdsi" in {row["variable"] for row in d["rows"]}
    assert "geda" in {s["id"] for s in d["sources"]["used"]}


def test_band_t_says_why_geda_is_not_applied_outside_its_footprint(alpha):
    r = alpha.get("/api/areas", params={"scope": "single_basin", **CUSCO, "level": 6, "bands": "T", "from_year": 1438, "to_year": 1470, **QUIET})
    assert r.status_code == 200
    d = r.json()
    assert {s["id"]: s["reason"] for s in d["sources"]["not_applied"]} == {"geda": "outside_footprint", "lbda_v3": "outside_footprint"}
    assert any(row["variable"].startswith("hyde_") for row in d["rows"])


def test_a_polity_slice_step_asks_only_for_the_member_ids(alpha):
    r = alpha.get("/api/areas", params={"scope": "polity", "polity": "Northern Song", "year": 961, "level": 8, "members_only": "true", **QUIET})
    assert r.status_code == 200
    d = r.json()
    assert set(d) == {"member_ids", "resolver"} and len(d["member_ids"]) > 100 and d["resolver"]["polity"] == "Northern Song"


def test_the_atlas_data_the_explorer_needs(alpha):
    r = alpha.get("/api/explorer/climate-class", params={"axis": "modality", "level": 6})
    assert r.status_code == 200 and r.json()["categories"]


def test_unknown_polity_is_a_404(alpha):
    r = alpha.get("/api/areas", params={"scope": "polity", "polity": "Nowhere Empire", "year": 1000, **QUIET})
    assert r.status_code == 404


CHACO = {"lat": 36.06, "lon": -107.96}             # inside LBDA's footprint
COLOGNE = {"lat": 50.9375, "lon": 6.9603}         # on the Rhine
SEA = {"lat": 0.0, "lon": -30.0}                  # open water


def _profile(alpha, **p):
    r = alpha.get("/api/profile", params={"level": 6, **p, **QUIET})
    assert r.status_code == 200, r.text[:300]
    return r.json()


def test_a_profile_with_and_without_a_name(alpha):
    named = _profile(alpha, **TIMBUKTU, name="Timbuktu")
    plain = _profile(alpha, **TIMBUKTU)
    assert named["sections"][0]["text"].startswith("Timbuktu sits at about")
    assert plain["sections"][0]["text"].startswith("This place sits at about") and plain["place"] is None
    assert {"basinatlas_v1", "resolve_ecoregions_2017"} <= {s["id"] for s in named["sources"]["used"]}
    # the link in the response points at this site: EDOPS_PUBLIC_URL is set on the service
    assert named["links"]["signature"].startswith(BASE + "/api/signature?scope=basin")


def test_a_profile_comes_from_the_store_and_the_build_date_is_shown(alpha):
    d = _profile(alpha, **TIMBUKTU)
    print(f"\nprofile store built {d['store_built']}")
    assert d["store_fallback"] is False and d["store_built"]


def test_a_level_8_profile_comes_from_the_level_8_store(alpha):
    """whgm WO-08: Level 8 is served, from the Level 8 rows of the store (loaded on the server)."""
    d = _profile(alpha, **TIMBUKTU, level=8)
    assert d["level_requested"] == d["level_served"] == 8 and str(d["hybas_id"])[1:3] == "08"
    assert d["store_fallback"] is False and "level_note" not in d


def test_a_profile_has_river_sentences_so_the_river_tables_are_there(alpha):
    d = _profile(alpha, **COLOGNE, name="Cologne", explain="true")
    units = {u["id"]: u["text"] for u in d["units"]}
    assert units["S3.1"] == "Cologne is on the Rhine."
    assert {"hydrorivers_v1", "openstreetmap", "wikidata"} <= {s["id"] for s in d["sources"]["used"]}


def test_scope_basin_serves_lbda_inside_its_footprint(alpha):
    r = alpha.get("/api/signature", params={**CHACO, "scope": "basin", "level": 6, "bands": "T", "from_year": 1100, "to_year": 1110, **QUIET})
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    assert d["signature_bands"]["T"]["lbda_pmdi"]["status"] == "ok" and len(d["signature_bands"]["T"]["lbda_pmdi"]["series"]) == 11
    assert "lbda_v3" in {s["id"] for s in d["sources"]["used"]}


@pytest.mark.parametrize("path,extra", [("/api/profile", {}), ("/api/signature", {"scope": "basin"})])
def test_open_water_is_a_404_with_sources(alpha, path, extra):
    r = alpha.get(path, params={**SEA, "level": 6, **extra, **QUIET})
    assert r.status_code == 404
    d = r.json()
    assert d["reason"] == "no_basin_nearby" and [s["id"] for s in d["sources"]["used"]] == ["basinatlas_v1"]
