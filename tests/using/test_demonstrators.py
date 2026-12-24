"""Using WO-02: the Demonstrators page, the two applets under it, and the links to them from the example pages."""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    return TestClient(app, follow_redirects=False)


def _active_pill(html):
    i = html.index('nav-link active')
    return html[i:html.index('</a>', i)].rsplit('>', 1)[1]


@pytest.mark.parametrize("path", ["/using", "/using/whg", "/dashboard", "/demonstrators"])
def test_the_header_has_the_demonstrators_pill_in_its_place(client, path):
    html = client.get(path).text
    labels = ["Home", "Dashboard", "Using EDOPS", "Demonstrators", "Data Explorer"]
    positions = [html.index(f">{label}</a>") for label in labels]
    assert positions == sorted(positions)


def test_the_demonstrators_page_has_its_intro_and_two_tiles(client):
    html = client.get("/demonstrators").text
    assert 'id="demo-intro"' in html and html.count('class="demo-card"') == 2
    assert html.index('href="/demonstrators/societies"') < html.index('href="/demonstrators/africa"')
    assert _active_pill(html) == "Demonstrators"


@pytest.mark.parametrize("path,tab", [("/demonstrators/societies", "soc"), ("/demonstrators/africa", "afr")])
def test_each_applet_is_a_full_page_under_the_demonstrators_pill(client, path, tab):
    r = client.get(path)
    assert r.status_code == 200
    html = r.text
    assert _active_pill(html) == "Demonstrators"
    assert "#edopTabs { display: none; }" in html and f'id="panel-{tab}"' in html
    assert '<a href="/demonstrators">Demonstrators</a> ›' in html
    assert ("getElementById('tab-afr')).show()" in html) == (tab == "afr")    # Societies is the page's first tab


def test_the_example_pages_link_to_their_applets(client):
    assert 'href="/demonstrators/societies"' in client.get("/using/societies").text
    africa = client.get("/using/africa").text
    assert 'href="/demonstrators/africa"' in africa and 'href="/demonstrators/societies"' in africa
