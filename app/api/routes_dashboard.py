"""
app/api/routes_dashboard.py
---------------------------
/api/profile: the environmental profile of a place. Public (WHG and other callers pass lat and lon; the profile is generated
at request time, scripts/edop/whg/profile_request.py). The Dashboard's Profile tab and /profiles read the same route in its
older mode, `hybas_id` given: the stored record of a basin, keyed by (level, hybas_id). For now that store is the ten sample
records in app/static/profiles (each names its own place and coordinates). In that mode lat and lon (both or neither) say
where the profile is for, and the route returns a record only when that place is within PLACE_MATCH_KM of the point asked
about; without them it returns the basin's record as it is. The `hybas_id` parameter is hidden from the public schema.
"""
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Response

router = APIRouter(prefix="/api", tags=["api"])

PROFILES_DIR = Path(__file__).resolve().parents[1] / "static" / "profiles"
PLACE_MATCH_KM = 10   # a sample record describes its own place: the point asked about must be this close
TIMEOUT_CACHE_S = 300   # cache lifetime of a profile whose river lookup timed out (nginx otherwise keeps a response 6 hours)


def _km(lat1, lon1, lat2, lon2) -> float:
    r = math.pi / 180
    a = math.sin((lat2 - lat1) * r / 2) ** 2 + math.cos(lat1 * r) * math.cos(lat2 * r) * math.sin((lon2 - lon1) * r / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


@lru_cache(maxsize=2)
def _by_basin(stamp: int) -> dict:
    """{hybas_id: record} for the stored records that have a basin; `stamp` (index.json's mtime) refreshes the cache."""
    out = {}
    for p in json.loads((PROFILES_DIR / "index.json").read_text(encoding="utf-8")):
        rec = json.loads((PROFILES_DIR / f"{p['slug']}.json").read_text(encoding="utf-8"))
        if not rec.get("no_basin") and rec.get("hybas_id") is not None:
            out[int(rec["hybas_id"])] = rec
    return out


@router.get("/profile", summary="Environmental profile of a place")
def get_profile(level: int = Query(6, description="Basin hierarchy level of the request: 6 or 8. A Level 8 request gets the profile of its Level 6 parent basin (an interim arrangement), and the response says so."),
                lat: Optional[float] = Query(None, ge=-90, le=90, description="Latitude of the place, decimal degrees, in [-90, 90]. Required (with lon)."),
                lon: Optional[float] = Query(None, ge=-180, le=180, description="Longitude of the place, decimal degrees, in [-180, 180]. Required (with lat)."),
                name: Optional[str] = Query(None, max_length=200, description="The place's name, used in the profile text. Without it the text is name-free (\"This place sits at about…\")."),
                explain: bool = Query(False, description="If true, add \"units\" (each statement with its scope) and the generator's working: the template lines chosen, each unit's trace, fill notes and provenance."),
                hybas_id: Optional[int] = Query(None, include_in_schema=False),
                response: Response = None):
    """Environmental profile of a place: rule-generated text in sections, each labelled with the scale it speaks for.

    EDOPS describes the environment of the coordinates or area it receives; it does not determine which place they represent.

    Response
    --------
    **The text**

    - `sections`: the profile, section by section, in reading order. Each has:
        - `id` and `title`, for example "S2" and "Climate"
        - `text`: the section as plain text
        - `runs`: the same text cut into pieces, so that ecoregion names can be links. Each piece has `t` (its text);
          a piece with `href` is a link (the ecoregion's OneEarth page). Joined in order, the `t` values give `text`.
          To show links, render the pieces one by one; otherwise use `text` and ignore `runs`.
        - `scope`: what the section mainly describes: "point" (the place itself), "basin" (the basin that contains it),
          "neighbours" (the basins that touch it) or "note" (about the figures). Setting also gives facts about the basin,
          and Climate and Land cover include comparisons with neighbouring basins.
    - `generated_text` (true) and `generated_by` ("edops-rules"): rules wrote the text from data
    - `citation`: how to cite this profile; the sources' own citations are in `sources`

    **Chart data, links and sources**

    - `monthly`: the basin's monthly climatology: `precip_mm` and `temp_c` (12 values each, January first), with
      `units`, `scope`, `level`, `source` and `note`
    - `links`: `ecoregions` (a list of `name` and `url`), `wikipedia` (may be null) and `signature` (the basin's full signature)
    - `sources`: `used` and `not_applied`; each source with its name, version, citation and licence

    **What the profile is of**

    - `place`, `name_given`: the name passed in, and whether one was
    - `lat`, `lon`: the point profiled
    - `hybas_id`: the basin the profile is for
    - `level_requested`, `level_served`: the level asked for and the level answered (always 6 for now)
    - `level_note`: present on a Level 8 request
    - `point_moved`: present when a point within 5 km of a basin but in none (the sea just off a coast) was moved to
      the nearest basin: `distance_m`, `from`, `to`
    - `no_basin`: false on every profile returned

    **Version and processing**

    - `generated`, `template_version`: when the profile was written, and the version of its wording
    - `store_fallback`: false when the basin's facts came from tables built in advance; true when they were computed
      from the source data at request time (slower, same result)
    - `store_built`: the date those tables were built; null when `store_fallback` is true

    **Special cases**

    - A point farther than 5 km from every basin returns 404 with `reason`, `detail`, `nearest_basin_km` and `sources`.
    - If the river lookup passes its time limit, the profile has no river sentences, HydroRIVERS is in `not_applied`
      with reason "timeout", and the response may be cached for 5 minutes only.
    - `explain=true` adds `units` (each statement with its own `scope`) and `explain` (the generator's working).

    **Example (abridged)**

    ```json
    {
      "place": "Tbilisi",
      "hybas_id": 2060616700,
      "level_served": 6,
      "sections": [
        {
          "id": "S1",
          "title": "Setting",
          "scope": "point",
          "text": "... It lies in the Azerbaijan shrub desert and steppe ecoregion. ...",
          "runs": [
            {"t": "... It lies in the "},
            {"t": "Azerbaijan shrub desert and steppe",
             "href": "https://www.oneearth.org/ecoregions/azerbaijan-shrub-desert-and-steppe/"},
            {"t": " ecoregion. ..."}
          ]
        }
      ],
      "monthly": {"precip_mm": [35.0, 40.0, "..."], "temp_c": [-5.9, -5.1, "..."]},
      "links": {"ecoregions": [{"name": "...", "url": "..."}], "wikipedia": "...", "signature": "..."},
      "store_fallback": false,
      "store_built": "2026-12-04"
    }
    ```
    """
    if hybas_id is not None:        # the stored record of a basin (Dashboard Profile tab, /profiles)
        if (lat is None) != (lon is None):
            raise HTTPException(status_code=422, detail="lat and lon go together.")
        if level != 6:
            raise HTTPException(status_code=404, detail="Stored profiles exist for Level 06 only.")
        rec = _by_basin((PROFILES_DIR / "index.json").stat().st_mtime_ns).get(hybas_id)
        if rec is None:
            raise HTTPException(status_code=404, detail="No stored profile for this basin.")
        if lat is not None and _km(lat, lon, rec["lat"], rec["lon"]) > PLACE_MATCH_KM:
            raise HTTPException(status_code=404, detail="No stored profile for this place.")
        return rec
    if level not in (6, 8):
        raise HTTPException(status_code=400, detail=f"Basin level {level} not available; supported levels: 6, 8")
    if lat is None or lon is None:
        raise HTTPException(status_code=422, detail="lat and lon are required.")
    from app.db.connection import db_connect
    from scripts.edop.whg import profile_request
    name = (name or "").strip() or None
    conn = db_connect()
    try:
        rec, moved = profile_request.build_profile(conn, lat, lon, level, name)
    finally:
        conn.close()
    if rec.get('rivers_timed_out'):     # X-Accel-Expires is the one nginx obeys here: it is set to ignore Cache-Control
        response.headers["X-Accel-Expires"] = str(TIMEOUT_CACHE_S)
        response.headers["Cache-Control"] = f"max-age={TIMEOUT_CACHE_S}"
    return profile_request.to_route_response(rec, level, moved, name, explain)
