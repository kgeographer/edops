"""Using WO-01: the splash (intro and five tiles), the example pages, and the redirects from the old tab links."""
import pytest
from fastapi.testclient import TestClient

from app.main import app

PAGES = {"societies": "Societies and Environment", "africa": "African Regions", "pueblo": "Pueblo Migration",
         "whg": "World Historical Gazetteer", "northern-song": "Northern Song Expansion"}


@pytest.fixture(scope="module")
def client():
    return TestClient(app, follow_redirects=False)


def test_the_splash_has_the_intro_and_five_tiles_in_order(client):
    html = client.get("/using").text
    assert 'id="using-intro"' in html and 'id="useTabs"' not in html and 'use-frame' not in html   # the help modal's iframe is not the page's
    hrefs = [f'href="/using/{s}"' for s in PAGES]
    positions = [html.index(h) for h in hrefs]
    assert positions == sorted(positions)
    assert html.count('class="use-card"') == 5


@pytest.mark.parametrize("slug,title", PAGES.items())
def test_each_page_has_its_breadcrumb_heading_and_foot_link(client, slug, title):
    r = client.get(f"/using/{slug}")
    assert r.status_code == 200
    assert f'<a href="/using">Using EDOPS</a> › {title}' in r.text
    assert f"<h1>{title}</h1>" in r.text and "← All examples" in r.text and "ph-inline" in r.text


def test_an_unknown_page_is_not_found(client):
    assert client.get("/using/nowhere").status_code == 404


def test_the_whg_page_has_the_narrative_and_examples_tabs(client):
    html = client.get("/using/whg").text
    assert 'id="tab-narrative"' in html and 'id="tab-examples"' in html and 'id="pf-places"' in html


@pytest.mark.parametrize("tab", PAGES)
def test_old_tab_links_land_on_their_page(client, tab):
    r = client.get(f"/using?tab={tab}")
    assert r.status_code == 307 and r.headers["location"] == f"/using/{tab}"


def test_the_old_overview_tab_stays_on_the_splash(client):
    assert client.get("/using?tab=overview").status_code == 200


def test_an_old_whg_tab_link_with_a_place_opens_the_examples_tab(client):
    r = client.get("/using?tab=whg&place=tbilisi&view=template")
    assert r.headers["location"] == "/using/whg?tab=examples&place=tbilisi&view=template"


def test_the_old_profiles_address_redirects_to_the_examples_tab(client):
    r = client.get("/profiles?place=tbilisi&view=template")
    assert r.status_code == 307 and r.headers["location"] == "/using/whg?tab=examples&place=tbilisi&view=template"
