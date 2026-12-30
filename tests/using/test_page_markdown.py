"""Using pages: '{figure NN}' markers and two- or three-space nested list items."""
from app.web.pages import _page_markdown


def test_figure_marker_becomes_placeholder():
    html = _page_markdown("Text.\n\n{figure 01}\n\nMore.")
    assert '<div class="use-img">figure 01</div>' in html and "{figure" not in html


def test_inline_braces_are_left_alone():
    assert "{figure 01} here" in _page_markdown("See {figure 01} here.")


def test_three_space_items_nest():
    html = _page_markdown("1. **Item.** Text:\n   - one\n   - two\n")
    assert html.index("<ul>") < html.index("</li>") and html.count("<li>") == 3
