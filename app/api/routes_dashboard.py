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
    "sections": the profile text by section, each with "text", "runs" (the text in pieces; an ecoregion name carries its
    OneEarth page as "href") and "scope", what the section mainly describes: "point" (the place itself), "basin" (the basin
    that contains it), "neighbours" (the basins that touch it) or "note" (about the figures). The scope is the section's main
    subject: Setting also gives facts about the basin, and Climate and Land cover include comparisons with neighbouring basins.
    "generated_text" (true) and "generated_by" ("edops-rules": rules wrote the text from data). "citation": how to cite the
    profile, naming EDOPS with its version and address, the date the profile was generated and the version of its wording
    templates; the sources' own citations are in "sources". "monthly": the basin's monthly climatology for a chart.
    "links": ecoregions, Wikipedia and the signature of the basin. "sources": {"used": [...], "not_applied": [...]}, each source
    that contributed to this profile with its name, version, citation and licence; if the river lookup passes its time limit,
    the profile has no river sentences, HydroRIVERS is in "not_applied" with reason "timeout", and the response may be cached
    for 5 minutes only. "hybas_id" and "level_served" say which basin the profile is
    for (always Level 6 for now); "level_note" appears on a Level 8 request. "template_version" and "generated" identify the
    wording and the time. "store_fallback" (true or false): the basin's facts are normally read from tables built in advance;
    true means this profile was computed from the source data at request time instead, which is slower and says the same.
    "store_built": the date those tables were built, or null where store_fallback is true. A point within 5 km of a basin but in none (the sea just off a coast) is moved to the nearest basin,
    and "point_moved" says by how far; the profile is of the moved point's basin. A point farther than 5 km from every basin
    returns 404 with a "reason". explain=true adds "units" (each statement with its own "scope") and "explain" (the generator's working).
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
