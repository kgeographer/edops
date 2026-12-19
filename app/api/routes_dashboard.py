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
from typing import List, Literal, Optional

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field, conlist, field_validator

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


_EXAMPLES = Path(__file__).resolve().parents[1] / "data" / "profile" / "examples"


def _example(name, summary):
    """A real response for Swagger (scripts/edop/whgmodal/whgm_wo08a_swagger_examples.py)."""
    return {200: {"content": {"application/json": {"examples": {name: {"summary": summary, "value": json.loads((_EXAMPLES / f"{name}.json").read_text())}}}}}}


@router.get("/profile", summary="Environmental profile of a place",
            responses=_example("get_tbilisi_l8", "Tbilisi at Level 8, no name (as WHG calls it)"))
def get_profile(level: int = Query(6, description="Basin hierarchy level: 6 (the default) or 8. A Level 8 basin is about a tenth the size of a Level 6 one (medians about 480 and 5,300 km²), so the profile describes the ground closer to the place and compares it with its own, smaller neighbours."),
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
    - `level_requested`, `level_served`: the level asked for and the level answered (the same)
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
    return _point_profile(lat, lon, level, (name or "").strip() or None, explain, response)


def _point_profile(lat, lon, level, name, explain, response):
    """The profile of one point, as GET gives it (the POST form uses it for the medoid)."""
    from app.db.connection import db_connect
    from scripts.edop.whg import profile_request
    conn = db_connect()
    try:
        rec, moved = profile_request.build_profile(conn, lat, lon, level, name)
    finally:
        conn.close()
    if rec.get('rivers_timed_out'):     # X-Accel-Expires is the one nginx obeys here: it is set to ignore Cache-Control
        response.headers["X-Accel-Expires"] = str(TIMEOUT_CACHE_S)
        response.headers["Cache-Control"] = f"max-age={TIMEOUT_CACHE_S}"
    return profile_request.to_route_response(rec, level, moved, name, explain)


class LocusBody(BaseModel):
    points: List[conlist(float, min_length=2, max_length=2)] = Field(..., min_length=1, description="The place's points, each [lon, lat] in decimal degrees (lon in [-180, 180], lat in [-90, 90]).", json_schema_extra={"doc_type": "array of [lon, lat]"})
    level: Literal[6, 8] = Field(6, json_schema_extra={"doc_type": "integer (6 or 8)"}, description="Basin hierarchy level: 6 (the default) or 8. The medoid, the other points and the other basins are all resolved at this level.")
    name: Optional[str] = Field(None, max_length=200, description="The place's name, used in the profile text.")
    explain: bool = Field(False, description="As for GET: adds `units` and `explain`.")

    @field_validator("points")
    @classmethod
    def _in_range(cls, pts):
        for lon, lat in pts:
            if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                raise ValueError(f"point [{lon}, {lat}] is out of range: each point is [lon, lat], lon in [-180, 180], lat in [-90, 90]")
        return pts


@router.post("/profile", summary="Environmental profile of a place given by several points",
             responses=_example("post_koblenz_l8", "Koblenz, seven points, Level 8, no name (as WHG calls it)"))
def post_profile(body: LocusBody, request: Request, background: BackgroundTasks, response: Response):
    """Environmental profile of a place given by several points (for example a WHG locus): one profile, naming the other basins the points fall in.

    Response
    --------
    **What EDOPS does with the points**

    - Duplicate points are dropped. The medoid is the distinct point with the least total geodesic distance to the others
      (a tie goes to the first by longitude, then latitude).
    - Points more than 5 km from the medoid are set aside. Of the rest, the 10 nearest the medoid are used.
    - The medoid is resolved as GET resolves a point (moved into a basin within 5 km if it lies in none). Its basin is the
      profile's basin, and it gives the Setting facts.
    - The other points are resolved the same way, at the level requested. A point with no basin within 5 km is set aside.
    - When points fall in other basins, one sentence at the end of Surroundings says so, with each basin's relation to the
      profile's basin.
    - A body with one point gives the same profile as GET for that point, plus `locus`.

    EDOPS describes the environment of the coordinates it receives; it does not determine which place they represent.

    **What comes back**

    The same as GET, plus `locus`:

    - `points_received`, `points_distinct`
    - `medoid`: `lon`, `lat`, `hybas_id` (the profile's basin)
    - `points_used`: `lon`, `lat`, `km` (from the medoid), `hybas_id`, and `point_moved` where a point was moved
    - `points_set_aside`: `lon`, `lat`, `km`, `reason` ("over 5 km from the medoid", "over the 10-point limit",
      "no basin within 5 km")
    - `other_basins`: `hybas_id`; `points`, how many used points lie in it; `relation` to the profile's basin: `dn1` (the
      profile's basin drains into it), `dnN` (through others), `up1` (it drains into the profile's basin), `upN` (through
      others), `same` (their water meets farther downstream), `other` (drains separately), `none` (does not meet the profile's
      basin)

    The request is not cached.

    **Example: Koblenz, seven points**

    ```json
    {"points": [[7.576916, 50.34635], [7.57883, 50.35357], [7.58401, 50.346249], [7.594395, 50.353328],
                [7.595885, 50.358468], [7.599486, 50.356728], [7.585528, 50.368806]], "level": 6}
    ```

    Response (abridged):

    ```json
    {
      "hybas_id": 2060420340,
      "sections": [{"id": "S6", "title": "Surroundings",
                    "text": "The basin is one of seven that meet here. ... Some of the points given for the place lie in one of the basins around it, whose water meets this basin's farther downstream."}],
      "locus": {
        "points_received": 7, "points_distinct": 7,
        "medoid": {"lon": 7.594395, "lat": 50.353328, "hybas_id": 2060420340},
        "points_used": [{"lon": 7.594395, "lat": 50.353328, "km": 0.0, "hybas_id": 2060420340}, "..."],
        "points_set_aside": [],
        "other_basins": [{"hybas_id": 2060420240, "points": 4, "relation": "same"}]
      }
    }
    ```
    """
    from app import query_log
    from scripts.edop.whg import locus
    sel = locus.select(body.points)
    lon, lat = sel['medoid']
    name = (body.name or "").strip() or None
    from scripts.edop.whg import wo04_fill
    with wo04_fill.locus_points(sel['distinct'] > 1):
        out = _point_profile(lat, lon, body.level, name, body.explain, response)
    from app.db.connection import db_connect
    conn = db_connect()
    try:
        others = locus.other_basins(conn, sel, out['hybas_id'], body.level)
    finally:
        conn.close()
    ex = locus.explained(name, others)
    if ex:
        text, unit, tpl, note = ex
        for sec in out['sections']:
            if sec['id'] == 'S6':
                sec['text'] = f"{sec['text']} {text}"
                sec['runs'] = sec['runs'] + [{'t': ' ' + text}]
        if body.explain:            # the sentence as a unit of S6, like the generator's own
            at = max((i for i, u in enumerate(out['units']) if u['id'].startswith('S6.')), default=len(out['units']) - 1) + 1
            out['units'].insert(at, dict(id='S6.locus', scope=unit['scope'], text=text))
            out['explain']['units']['S6.locus'] = unit
            out['explain']['template']['S6'] = out['explain']['template']['S6'] + [dict(type='text', text=' ')] + tpl
            out['explain']['notes'] = out['explain']['notes'] + [note]
    out['locus'] = dict(points_received=sel['received'], points_distinct=sel['distinct'],
                        medoid=dict(lon=sel['medoid'][0], lat=sel['medoid'][1], hybas_id=out['hybas_id']),
                        points_used=sel['used'], points_set_aside=sel['set_aside'], other_basins=others)
    background.add_task(query_log._write, query_log.profile_row(request, lat, lon, body.level, name))
    return out
