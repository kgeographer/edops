import re
import json
from pathlib import Path
from urllib.parse import quote, urlencode
from fastapi import APIRouter, Request
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates

from app import site_mode
from app.settings import settings

router = APIRouter(include_in_schema=False)

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"
STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
print("TEMPLATES_DIR =", TEMPLATES_DIR)


def _static_mtime(relpath: str) -> int:
    """Cache-bust stamp for a static asset that changes during active work."""
    try:
        return int((STATIC_DIR / relpath).stat().st_mtime)
    except OSError:
        return 0


# Available in every template as static_v('css/site.css') -> mtime int, for
# ?v= cache-busting on tracked CSS/JS (StaticFiles sends no Cache-Control).
templates.env.globals["static_v"] = _static_mtime
templates.env.globals["mapbox_token"] = settings.MAPBOX_TOKEN or ""
templates.env.globals["version_label"] = settings.EDOPS_VERSION_LABEL
templates.env.globals["is_alpha"] = site_mode.is_alpha        # the v1 alpha site mode, read when a page renders
templates.env.globals["live_v04_url"] = lambda: settings.EDOPS_LIVE_V04_URL
templates.env.globals["alpha_date"] = lambda: settings.EDOPS_ALPHA_DATE


def _render(request: Request, name: str, **context):
    return templates.TemplateResponse(request, name, context)


PERMALINK_V = 1   # version of the Dashboard's URL parameters; defaults: single basin, Level 06, bands A to E
EXAMPLES_PATH = Path(__file__).with_name("dashboard_examples.json")


def _example_url(params: dict) -> str:
    return "/dashboard?" + urlencode(params, quote_via=quote)


def _dashboard_examples() -> dict:
    """The example places for the splash and Dashboard dropdowns, each with the Dashboard URL that opens it."""
    d = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))
    for s in d["settlements"]:
        s["url"] = _example_url({"lat": s["lat"], "lon": s["lon"], "name": s["name"], "v": PERMALINK_V})
    for p in d["polities"]:
        p["url"] = _example_url({"scope": "polity", "polity": p["name"], "v": PERMALINK_V})
    return d


def _workbench_ctx() -> dict:
    """Cache-bust stamps for the African Regions tab's static geojson artifacts."""
    return {
        "lovejoy_v":       _static_mtime("workbench/lovejoy_regions.geojson"),
        "afr_societies_v": _static_mtime("workbench/afr_societies.geojson"),
        "afr_rivers_v":    _static_mtime("workbench/afr_rivers.geojson"),
    }


@router.get("/")
def index(request: Request):
    host = request.headers.get("host", "")
    if "edops" in host or site_mode.is_alpha():
        return _render(request, "edops.html", examples=_dashboard_examples())
    if "workbench" in host:
        return _render(request, "workbench.html", **_workbench_ctx())
    return _render(request, "index.html")

@router.get("/favicon.ico")
def favicon():
    """Browsers ask for this by default, whatever the page's own link tags say."""
    return FileResponse(STATIC_DIR / "images" / "favicon.ico", media_type="image/x-icon")

@router.get("/dashboard")
def dashboard(request: Request):
    return _render(request, "dashboard.html", examples=_dashboard_examples())

def _profile_places() -> list:
    return json.loads((STATIC_DIR / "profiles" / "index.json").read_text())


USING_DIR = Path(__file__).resolve().parents[1] / "content" / "using"
USING_PAGES = {"societies": "Societies and Environment",
               "africa": "African Regions",
               "pueblo": "Pueblo Migration",
               "northern-song": "Northern Song Expansion",
               "whg": "World Historical Gazetteer"}
# Kind of each page: a band on its splash tile and a pill beside its title (colors in using.html / using_page.html).
USING_KINDS = {"societies": "Demonstrator", "africa": "Demonstrator", "pueblo": "Worked example",
               "northern-song": "Worked example", "whg": "Integration"}


def _kind_pill(slug: str) -> str:
    kind = USING_KINDS.get(slug)
    return f'<span class="use-kind use-kind-{kind.split()[0].lower()}">{kind}</span>' if kind else ""


DEMO_DIR = Path(__file__).resolve().parents[1] / "content" / "demonstrators"
DEMO_PAGES = {"societies": "Societies", "africa": "African Regions"}


FIGURE_RE = re.compile(r"^( *)\{figure\s+(\d+)(\s+right)?\s*:?\s*([^}]*)\}[ \t]*$", re.M)
NESTED_ITEM_RE = re.compile(r"^ {2,3}(?=(?:[-*+]|\d+\.)\s)", re.M)
USING_IMG_DIR = Path(__file__).resolve().parents[1] / "static" / "images" / "using"


def _figure(slug: str, m: re.Match) -> str:
    """'{figure NN: label}': the image {slug}_figNN.jpg, linked to itself, if it exists; otherwise a placeholder box.
    '{figure NN right: label}' floats a small image right; put the line directly above a paragraph's text."""
    pad, num, right, label = m.group(1), m.group(2), m.group(3), m.group(4).strip()
    pad = "    " if pad else ""  # indented: stays inside the list item above
    name = f"{slug}_fig{num}.jpg"
    if (USING_IMG_DIR / name).exists():
        src = f"/static/images/using/{name}"
        if right:
            return f'{pad}<a class="use-float" href="{src}"><img src="{src}" alt="{label}"></a>'
        return f"{pad}[![{label}]({src})]({src})"
    return f'{pad}<div class="use-img">figure {num}{": " + label if label else ""}</div>'


FIGURES_RE = re.compile(r"^( *)\{figures\s+([^}]*)\}[ \t]*$", re.M)


def _figures(slug: str, m: re.Match) -> str:
    """'{figures 02a=Profile 02b=The signature: label}': a row of small images, each captioned and linked to itself.
    Captions may hold spaces and colons; the label is the text after the last colon."""
    pad = "    " if m.group(1) else ""
    body, _, label = m.group(2).rpartition(":")
    if not body:
        body, label = label, ""
    label, cells = label.strip(), []
    for item in re.split(r"\s+(?=\d+[a-z]?=)", body.strip()):
        num, _, cap = item.partition("=")
        num, cap = num.strip(), cap.strip()
        name = f"{slug}_fig{num}.jpg"
        if (USING_IMG_DIR / name).exists():
            src = f"/static/images/using/{name}"
            body = f'<a href="{src}"><img src="{src}" alt="{cap or label}"></a>'
        else:
            body = f'<div class="use-img">figure {num}</div>'
        cells.append(f"<figure>{body}<figcaption>{cap}</figcaption></figure>")
    return f'{pad}<div class="use-figrow" title="{label}">{"".join(cells)}</div>'


def _page_markdown(text: str, slug: str) -> str:
    """A Using page's markdown as HTML: a '{figure NN: label}' line becomes its image or a placeholder box, and a list
    item indented two or three spaces nests under the item above (Python-Markdown itself wants four)."""
    import markdown
    text = FIGURES_RE.sub(lambda m: _figures(slug, m), text)
    text = FIGURE_RE.sub(lambda m: _figure(slug, m), text)
    text = NESTED_ITEM_RE.sub("    ", text)
    return EXTERNAL_LINK_RE.sub(r'<a target="_blank" rel="noopener" href="\1"', markdown.markdown(text))


EXTERNAL_LINK_RE = re.compile(r'<a href="(https?://[^"]+)"')  # links off the site open in a new tab


def _splash(path: Path, pages: dict) -> tuple[str, list[dict]]:
    """Split a splash markdown file into its intro and one tile per '## Name' heading."""
    import markdown
    parts = re.split(r"^## +(.+?)\s*$", path.read_text(), flags=re.M)
    by_name = {v: k for k, v in pages.items()}
    tiles = []
    for name, text in zip(parts[1::2], parts[2::2]):
        if name not in by_name:
            raise ValueError(f"{path.name}: tile '{name}' matches no page ({', '.join(pages.values())})")
        img = re.search(r"^!\[.*$", text, flags=re.M)
        if img:
            text = text.replace(img.group(0), "")
        tiles.append({"slug": by_name[name], "name": name, "kind": USING_KINDS.get(by_name[name]) if pages is USING_PAGES else None, "text": markdown.markdown(text.strip()),
                      "img": markdown.markdown(img.group(0)) if img else None})
    return markdown.markdown(parts[0].strip()), tiles


@router.get("/using")
def using(request: Request):
    from fastapi.responses import RedirectResponse
    tab = request.query_params.get("tab")
    if tab in USING_PAGES:                                  # old tab links land on the matching page
        params = {k: v for k, v in request.query_params.items() if k in ("place", "view")}
        if tab == "whg" and params:
            params = {"tab": "examples", **params}
        return RedirectResponse(url=f"/using/{tab}" + ("?" + urlencode(params) if params else ""), status_code=307)
    intro, tiles = _splash(USING_DIR / "_splash.md", USING_PAGES)
    return _render(request, "using.html", intro=intro, tiles=tiles)


@router.get("/using/{slug}")
def using_page(request: Request, slug: str):
    """One Using EDOPS example page, rendered from app/content/using/<slug>.md."""
    from fastapi import HTTPException
    if slug not in USING_PAGES:
        raise HTTPException(status_code=404)
    body = _page_markdown((USING_DIR / f"{slug}.md").read_text(), slug)
    body = body.replace("</h1>", f" {_kind_pill(slug)}</h1>", 1)
    extra = {"places": _profile_places()} if slug == "whg" else {}
    return _render(request, "using_page.html", slug=slug, title=USING_PAGES[slug], body=body, **extra)

@router.get("/demonstrators")
def demonstrators(request: Request):
    intro, tiles = _splash(DEMO_DIR / "_splash.md", DEMO_PAGES)
    return _render(request, "demonstrators.html", intro=intro, tiles=tiles)


@router.get("/demonstrators/societies")
def demonstrators_societies(request: Request):
    return _render(request, "workbench.html", demo="soc", demo_title="Societies", **_workbench_ctx())


@router.get("/demonstrators/africa")
def demonstrators_africa(request: Request):
    return _render(request, "workbench.html", demo="afr", demo_title="African Regions", **_workbench_ctx())


@router.get("/about")
def about(request: Request):
    return _render(request, "about.html")

@router.get("/edop")
def edop_redirect():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/edops", status_code=301)

@router.get("/sandbox")
def sandbox(request: Request):
    return _render(request, "sandbox.html")

@router.get("/sandbox/lookup")
def sandbox_lookup_redirect():
    # Old Lookup page is abandoned (Karl, 2026-08-03) -- no route renders it anymore. Renamed to
    # sandbox_v03.html and kept in app/templates/, harmless, just never called. Old bookmarks/links
    # land on the new canonical /sandbox.
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/sandbox", status_code=301)

@router.get("/sandbox/explorer")
def sandbox_explorer(request: Request):
    return _render(request, "explorer.html")

@router.get("/edops")
def edops(request: Request):
    return _render(request, "edops.html", examples=_dashboard_examples())

@router.get("/polities")
def polities(request: Request):
    return _render(request, "cliopatria.html")


@router.get("/profiles")
def profiles(request: Request):
    """The sample profiles now live on the Using EDOPS WHG page's Examples tab; this keeps old links working (place and view carry over)."""
    from fastapi.responses import RedirectResponse
    params = {"tab": "examples", **{k: v for k, v in request.query_params.items() if k in ("place", "view")}}
    return RedirectResponse(url="/using/whg?" + urlencode(params), status_code=307)

@router.get("/workbench")
def workbench(request: Request):
    return _render(request, "workbench.html", **_workbench_ctx())

@router.get("/sandbox/lookup3")
def sandbox_lookup3_compat(request: Request):
    return _render(request, "sandbox.html")


# --- Computing Place reorg (2026-08-03): new canonical URLs under edops.computingplace.org.
# /sandbox and /sandbox/lookup above are already repointed (old sandbox.html abandoned);
# /sandbox/explorer stays exactly as it is, untouched.

@router.get("/explorer")
def explorer(request: Request):
    return _render(request, "explorer.html")
