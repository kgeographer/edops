"""Splash tiles read from markdown: every heading matches a page, and a bad heading is an error."""
import pytest
from app.web.pages import _splash, USING_DIR, USING_PAGES, DEMO_DIR, DEMO_PAGES


@pytest.mark.parametrize("path,pages", [(USING_DIR / "_splash.md", USING_PAGES), (DEMO_DIR / "_splash.md", DEMO_PAGES)])
def test_every_page_has_one_tile(path, pages):
    intro, tiles = _splash(path, pages)
    assert intro
    assert sorted(t["slug"] for t in tiles) == sorted(pages)


def test_image_line_becomes_tile_image(tmp_path):
    f = tmp_path / "s.md"
    f.write_text("Intro.\n\n## Societies\n\nText.\n\n![alt](/static/x.png)\n")
    _, [t] = _splash(f, {"societies": "Societies"})
    assert '<img alt="alt" src="/static/x.png"' in t["img"] and "img" not in t["text"]


def test_unknown_heading_is_an_error(tmp_path):
    f = tmp_path / "s.md"
    f.write_text("Intro.\n\n## Nowhere\n\nText.\n")
    with pytest.raises(ValueError, match="Nowhere"):
        _splash(f, {"societies": "Societies"})
