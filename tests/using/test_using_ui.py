"""Using WO-01 in a browser: tiles open their pages, the breadcrumb stays in view and leads back, the WHG examples work."""
from urllib.parse import urlparse

SLUGS = ["societies", "africa", "pueblo", "whg", "northern-song"]


def _path(page):
    return urlparse(page.url).path


def test_each_tile_opens_its_page_and_the_breadcrumb_and_foot_link_lead_back(dashboard_server, page):
    for i, slug in enumerate(SLUGS):
        page.goto(dashboard_server + "/using", wait_until="load")
        page.locator(".use-card").nth(i).click()
        page.wait_for_load_state("load")
        assert _path(page) == f"/using/{slug}"
        page.click(".use-crumb a")
        page.wait_for_load_state("load")
        assert _path(page) == "/using"
    page.goto(dashboard_server + "/using/pueblo", wait_until="load")
    page.click(".use-foot a")
    page.wait_for_load_state("load")
    assert _path(page) == "/using"


def test_the_breadcrumb_stays_in_view_when_the_page_scrolls(dashboard_server, page):
    page.set_viewport_size({"width": 1200, "height": 500})
    page.goto(dashboard_server + "/using/societies", wait_until="load")
    page.evaluate("window.scrollTo({top: document.body.scrollHeight, behavior: 'instant'})")
    assert page.evaluate("window.scrollY") > 0
    top = page.evaluate("document.querySelector('.use-crumb').getBoundingClientRect().top")
    assert 0 <= top < 5


def test_the_whg_examples_tab_lists_the_samples_and_switches_level(dashboard_server, page):
    """whgm WO-08: Koblenz at Level 8 is its 34 km² basin; the level is kept in the address; Tristan da Cunha has no Level 8."""
    page.goto(dashboard_server + "/using/whg?tab=examples&place=koblenz", wait_until="load")
    page.wait_for_selector("#pane-examples.active")
    page.wait_for_selector("#pf-places .nav-link", timeout=30000)
    assert page.locator("#pf-places .nav-link").count() == 11   # the ten samples and Koblenz
    page.wait_for_function("document.getElementById('pf-meta').textContent.startsWith('Level 6')", timeout=30000)
    page.click("#pf-levels button[data-level='8']")
    page.wait_for_function("document.getElementById('pf-meta').textContent.startsWith('Level 8 basin of about 34 km²')", timeout=30000)
    assert page.evaluate("new URLSearchParams(location.search).get('level')") == "8"
    page.click("#pf-places .nav-link:has-text('Tristan da Cunha')")
    page.wait_for_function("document.querySelector(\"#pf-levels button[data-level='8']\").disabled", timeout=30000)
    assert page.evaluate("new URLSearchParams(location.search).get('tab')") == "examples"


def test_each_demonstrators_tile_opens_its_applet_with_its_tab_showing(dashboard_server, page):
    for i, (path, panel) in enumerate([("/demonstrators/societies", "#panel-soc"), ("/demonstrators/africa", "#panel-afr")]):
        page.goto(dashboard_server + "/demonstrators", wait_until="load")
        page.locator(".demo-card").nth(i).click()
        page.wait_for_load_state("load")
        assert _path(page) == path
        page.wait_for_selector(panel, state="visible", timeout=30000)
        assert not page.is_visible("#edopTabs")
