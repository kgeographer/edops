"""
app/api/routes_common.py
-------------------------
Routes and helpers shared by more than one page (Sandbox, Workbench, Explorer,
Cliopatria viewer). See docs/edop/routes_audit.txt for the classification this
split is based on — re-run that audit after adding/removing/renaming any route
before assuming a helper is still page-scoped.
"""
import json
import math
import re
import ssl
import urllib.parse
import urllib.request
from bisect import bisect_left, bisect_right
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import certifi
from fastapi import APIRouter, HTTPException, Query

from app.db.signature import get_signature
from app.db.temporal import get_temporal_context
from app.db.hyde import get_hyde_land_use
from app.db.connection import db_connect
from app.settings import settings
from scripts.edop.areas import source_registry
from scripts.edop.areas.engine import (
    areal_signature, areal_signature_polygon, band_t_geda_for_point, band_t_lbda_for_point, CAVEAT_TEXTS, NoBasinsError,
    BandTTimeLimit, resolve_point,
)
from scripts.edop.areas.source_registry import Decision

router = APIRouter(prefix="/api", tags=["api"])

SIGNATURE_VERSION = "0.5"  # meta.signature_version of every signature response


def _geda_for_basin(lat: float, lon: float, level: int, from_year: int, to_year: int):
    """GEDA for scope=basin Band T: (the `geda_scpdsi` block or None, the registry decision, an optional note).

    The engine's GEDA block runs on the containing basin's polygon. The block is a compact series (per-year weighted
    mean with p10 and p90 over the cells, no histograms), or {status: not_applied, reason} when the place or span is
    outside what GEDA can give. A source the registry leaves out silently (not permitted, not served) gives no block."""
    conn = db_connect()
    try:
        res = band_t_geda_for_point(lat, lon, level, from_year, to_year, conn)
    finally:
        conn.close()
    d = res.decision
    if not d.applied:
        reported = d.reason in source_registry.REPORTED_REASONS
        return ({"status": "not_applied", "reason": d.reason} if reported else None), d, res.note
    series = []
    for r in res.rows:
        dist = (r["detail"] or {}).get("distribution") or {}
        item = {"year": r["year"], "scpdsi": round(r["representative_raw"], 4), "p10": dist.get("p10"), "p90": dist.get("p90")}
        if "geda_observed" in r["caveat"]:
            item["observed"] = True
        series.append(item)
    values = [s["scpdsi"] for s in series]
    block = {
        "status": "low_coverage" if d.flag else "ok",
        "n_cells": res.rows[0]["n_units"],
        "coverage": round(d.coverage, 3),
        "mean": round(sum(values) / len(values), 4),
        "min": min(values),
        "max": max(values),
        "series": series,
        "caveat": CAVEAT_TEXTS["geda_caveat"],
    }
    return block, d, res.note


def _lbda_for_basin(lat: float, lon: float, level: int, from_year: int, to_year: int):
    """LBDA for scope=basin Band T: (the `lbda_pmdi` block or None, the registry decision, an optional note).

    As _geda_for_basin, on the engine's LBDA block (contiguous US, June-August PMDI, 0-2025 CE; not comparable with GEDA's
    scPDSI). Coverage is judged year by year, so the span may come back clipped (the `sources` entry says so) and the note
    names early years that cover clearly less of the basin. `coverage` and `n_cells` are those of the final year returned."""
    conn = db_connect()
    try:
        res = band_t_lbda_for_point(lat, lon, level, from_year, to_year, conn)
    finally:
        conn.close()
    d = res.decision
    if not d.applied:
        reported = d.reason in source_registry.REPORTED_REASONS
        return ({"status": "not_applied", "reason": d.reason} if reported else None), d, res.note
    series = []
    for r in res.rows:
        dist = (r["detail"] or {}).get("distribution") or {}
        item = {"year": r["year"], "pmdi": round(r["representative_raw"], 4), "p10": dist.get("p10"), "p90": dist.get("p90")}
        if "lbda_instrumental" in r["caveat"]:
            item["instrumental"] = True
        series.append(item)
    values = [s["pmdi"] for s in series]
    block = {
        "status": "low_coverage" if any(r["status"] == "low_coverage" for r in res.rows) else "ok",
        "n_cells": res.rows[-1]["n_units"],
        "coverage": round(res.rows[-1]["coverage"], 3),
        "mean": round(sum(values) / len(values), 4),
        "min": min(values),
        "max": max(values),
        "series": series,
        "caveat": CAVEAT_TEXTS["lbda_caveat"],
    }
    return block, d, res.note


def _fold_scope_into_meta(scope_obj: Dict[str, Any], query: Dict[str, Any]) -> Dict[str, Any]:
    """engine.py's assemble_payload() returns a 'scope' dict that mixes request-echo
    fields (lat/lon/radius_km/level for buffer, level for area -- already in meta.query)
    with genuine result data (n_units, unit_type, member_ids / marginal_exposure). Drop
    whatever's already in query so meta.scope carries only the non-duplicated part.
    Route-level only -- engine.py's own return shape (and /api/areas, which returns it
    unmodified) is untouched."""
    return {k: v for k, v in scope_obj.items() if k not in query}


def _data_sources_block(level: int) -> Dict[str, str]:
    """Shared meta.data_sources content for every /api/signature scope -- level-dependent
    only in the basin line. Factored out 2026-09-14 so basin/buffer/area's meta blocks
    can't silently drift apart."""
    return {
        "basin": f"HydroATLAS v1.0 / BasinATLAS Level 0{level}",
        "elevation_point": "OpenTopoData (mapzen DEM, ~30m) with Open-Meteo fallback",
        "temporal_climate": "LMR v2.1 (Tardif et al. 2019); 0–2000 CE; 2°×2° grid, annual",
        "volcanic": "eVolv2k v4 (Sigl & Toohey 2024)",
        "land_use_temporal": "HYDE 3.5 (Klein Goldewijk et al. 2017); 10000 BCE–2023 CE; ~10 km resolution",
        "temporal_drought": "GEDA (Cook et al. 2024); 1000–2020 CE; 0.5° grid; Eurasia",
        "temporal_drought_conus": "LBDA v3 (Cook et al. 2010; NOAA NCEI); 0–2025 CE; 0.5° grid; contiguous US",
    }


@router.get("/health", summary="Liveness check")
def health():
    """Confirm the service is running.

    Response
    --------
    {"status": "ok"}
    """
    return {"status": "ok"}


# -----------------------
# WHG suggest/entity helpers — shared by Sandbox's /whg/suggest and
# Workbench's /resolve. (WHG reconcile+extend helpers, used only by
# /whg-reconcile, live in routes_workbench.py instead.)
# -----------------------

def _http_get_json(url: str, timeout_sec: int = 20) -> Dict[str, Any]:
    ctx = ssl.create_default_context(cafile=certifi.where())
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://whgazetteer.org/",
    })
    with urllib.request.urlopen(req, timeout=timeout_sec, context=ctx) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw)


def _whg_suggest_first(prefix: str) -> Optional[Dict[str, Any]]:
    """Call WHG suggest endpoint and return the top-ranked result, if any."""
    if not settings.WHG_API_TOKEN:
        raise HTTPException(status_code=500, detail="WHG_API_TOKEN not configured on server")

    params = {
        "prefix": prefix,
        "limit": 3,
        "cursor": 0,
        "exact": "false",
        "type": "place",
        "token": settings.WHG_API_TOKEN,
    }

    url = "https://whgazetteer.org/suggest/entity?" + urllib.parse.urlencode(params)
    data = _http_get_json(url)
    results = data.get("result") or []
    return results[0] if results else None


def _whg_suggest(prefix: str, limit: int = 5, fclasses: str = None, countries: str = None) -> List[Dict[str, Any]]:
    """Call WHG suggest endpoint and return up to `limit` results."""
    if not settings.WHG_API_TOKEN:
        raise HTTPException(status_code=500, detail="WHG_API_TOKEN not configured on server")

    params = {
        "prefix": prefix,
        "limit": limit,
        "cursor": 0,
        "type": "place",
        "token": settings.WHG_API_TOKEN,
    }
    if fclasses:
        params["fclasses"] = fclasses
    if countries:
        params["countries"] = countries

    url = "https://whgazetteer.org/suggest/entity?" + urllib.parse.urlencode(params)
    data = _http_get_json(url)
    return data.get("result") or []


def _whg_entity(place_id: str) -> Dict[str, Any]:
    """Fetch WHG entity detail for a place id (e.g. 'place:5424806')."""
    if not settings.WHG_API_TOKEN:
        raise HTTPException(status_code=500, detail="WHG_API_TOKEN not configured on server")

    encoded_id = urllib.parse.quote(place_id, safe="")
    token = urllib.parse.quote(settings.WHG_API_TOKEN)
    url = f"https://whgazetteer.org/entity/{encoded_id}/api?token={token}"
    return _http_get_json(url)


def _http_post_json(url: str, payload: Dict[str, Any], headers: Dict[str, str] = None,
                    timeout_sec: int = 25) -> Dict[str, Any]:
    ctx = ssl.create_default_context(cafile=certifi.where())
    data = json.dumps(payload).encode("utf-8")
    hdr = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "EDOPS/0.4 (+https://edops.computingplace.org)",
        "Referer": "https://whgazetteer.org/",
    }
    if headers:
        hdr.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdr, method="POST")
    with urllib.request.urlopen(req, timeout=timeout_sec, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _whg_reconcile(queries: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """POST a batch of WHG /reconcile queries. `queries` maps arbitrary ids -> query
    objects (query, mode, countries, fclasses, bounds, limit, ...). Returns the raw
    response keyed by the same ids, each `{ "result": [ {id, name, score, alt_names,
    ccodes, repr_point [lon,lat], place_types, ...}, ... ] }`.

    NB (probed 2026-09-09): `fclasses` and `bounds` do not compose at WHG -- sending
    both yields zero results. Country queries use fclasses; bbox queries must not.
    """
    if not settings.WHG_API_TOKEN:
        raise HTTPException(status_code=500, detail="WHG_API_TOKEN not configured on server")
    data = _http_post_json(
        "https://whgazetteer.org/reconcile",
        {"queries": queries},
        headers={"Authorization": f"Bearer {settings.WHG_API_TOKEN}"},
    )
    return data if isinstance(data, dict) else {}


def _extract_lonlat(entity: Dict[str, Any]) -> Optional[Tuple[float, float]]:
    """Extract (lon, lat) from a WHG entity response."""
    # Current format: GeoJSON Feature with geometry.coordinates
    geom = entity.get("geometry") or {}
    if geom.get("type") == "Point":
        coords = geom.get("coordinates") or []
        if len(coords) >= 2:
            return float(coords[0]), float(coords[1])

    # Legacy format: geoms[0].geojson.coordinates
    geoms = entity.get("geoms") or []
    if geoms:
        g0 = geoms[0] or {}
        gj = g0.get("geojson")
        if isinstance(gj, dict):
            coords = gj.get("coordinates")
            if isinstance(coords, (list, tuple)) and len(coords) >= 2:
                return float(coords[0]), float(coords[1])
        coords = g0.get("coordinates")
        if isinstance(coords, (list, tuple)) and len(coords) >= 2:
            return float(coords[0]), float(coords[1])
        centroid = g0.get("centroid")
        if isinstance(centroid, (list, tuple)) and len(centroid) >= 2:
            return float(centroid[0]), float(centroid[1])

    return None


@router.get("/signature", summary="Environmental signature for a coordinate")
def signature(
    lat: Optional[float] = Query(None, ge=-90, le=90, description=(
        "Latitude, decimal degrees, in [-90, 90]. Required for scope=basin/buffer."
    )),
    lon: Optional[float] = Query(None, ge=-180, le=180, description=(
        "Longitude, decimal degrees, in [-180, 180]. Required for scope=basin/buffer."
    )),
    bands: str = Query("ABCDE", description=(
        "Which signature bands to include, e.g. \"ABCDE\" or \"ABCDET\"."
    )),
    level: int = Query(6, description="Basin hierarchy level: 8 or 6."),
    from_year: Optional[int] = Query(None, description="Start year CE for Band T temporal enrichment (0–2000)."),
    to_year: Optional[int] = Query(None, description="End year CE for Band T temporal enrichment (0–2000)."),
    flat: bool = Query(False, description=(
        "If true, return flat field values instead of nested signature_bands; Band T "
        "temporal data appears at key \"temporal\" rather than in signature_bands."
    )),
    place_links: Optional[str] = Query(None, description=(
        "Comma-separated gazetteer identifiers (e.g. \"wd:Q220,gn:3169070\") to echo into "
        "meta.query.place_links."
    )),
    scope: str = Query(..., description=(
        "'basin': raw values for the one basin containing this point -- the shape documented "
        "below. 'buffer': aggregate distribution over the basins within radius_km of this "
        "point -- a different shape (variables/shortfall/caveats/meta). 'area': same shape as "
        "buffer, aggregated over the basins within an arbitrary polygon instead of a radius -- "
        "see geom_wkt."
    )),
    radius_km: Optional[float] = Query(None, description="Buffer radius in km. Required for scope=buffer."),
    geom_wkt: Optional[str] = Query(None, description=(
        "WKT geometry (SRID 4326), POLYGON or MULTIPOLYGON only. Required for scope=area."
    )),
    detail: bool = Query(False, description="scope=buffer/area only: include per-variable histogram/detail objects."),
):
    """Return an environmental signature.

    Response
    --------
    **The shape depends on `scope`.** `basin` returns the values of one basin; `buffer` and `area` return distributions
    over several basins.

    **scope=basin**

    - Basin identity and geometry fields (`id`, `hybas_id`, `geom_geojson`, ...)
    - `signature_bands`: one entry per requested band, keyed by band letter, each with:
        - `label`
        - `items`: a list of `key`, `label`, `value` and `unit` (from the variable catalog; null where none applies)
    - With `flat=true`: the same identity and geometry fields, and every variable as a top-level key (no
      `signature_bands`), and `units`, mapping each variable that has a unit to it; Band T is at the top-level key
      `temporal`
    - `point_moved`: present when a point within 5 km of a basin but in none (the sea just off a coast) was moved to
      the nearest basin: `distance_m`, `from`, `to`
    - A point farther than 5 km from every basin returns 404 with `reason`, `detail`, `nearest_basin_km` and `sources`

    **Band T on scope=basin**

    - Requires `from_year` and `to_year` (422 without them)
    - Nests under `signature_bands["T"]`, with its own `_status` ("ok" or "error")
    - Holds the LMR and eVolv2k series, the HYDE epochs, and the two drought blocks below
    - `geda_scpdsi` (GEDA: Eurasia, 1000-2020 CE), either:
        - `status` ("ok" or "low_coverage"), `n_cells`, `coverage`, `mean`, `min`, `max`, `caveat`, and `series`
          (a list of `year`, `scpdsi`, `p10`, `p90` and sometimes `observed`)
        - or `status` "not_applied" with `reason` "outside_footprint", "outside_span" or "below_coverage_floor", when
          the place, the span or the share of the basin that GEDA's cells cover is outside what GEDA can give (the
          response's `sources` block records the same)
    - `lbda_pmdi` (LBDA: contiguous US, June-August PMDI, 0-2025 CE):
        - The same shape, with `pmdi` in each series item and `instrumental` true for 1900 onward
        - Its own index, not comparable with GEDA's scPDSI
        - Coverage is judged year by year, so the span may be returned clipped; the `sources` entry for LBDA says
          which years were returned and names early years that cover clearly less of the basin
        - `n_cells` and `coverage` are those of the final year returned

    **scope=buffer and scope=area**

    - `variables`: one object per requested variable, a distribution summary over the member basins (not an average)
    - `shortfall` and `caveats`
    - `flat` and `place_links` apply to `basin` only and are ignored here
    - Band T requires `from_year` equal to `to_year` (a single year): here it returns one row per HYDE epoch or LMR
      year per member basin, so a range would be very large
    - Band T includes GEDA rows (variable `geda_scpdsi`) and LBDA rows (variable `lbda_pmdi`) where they apply

    **All three scopes**

    - `meta`: `signature_version`, `generated`, `query` (the request echoed back), `scope` and `data_sources`
    - `meta.scope` is:
        - basin: `type` "containing_basin" and `basin_level`
        - buffer: `type`, `n_units`, `unit_type` and `member_ids`
        - area: `type`, `n_units`, `unit_type` and `marginal_exposure`

    **More**

    - What each band and key means: the [Codebook](/docs/codebook/)
    - Full worked responses: [scope=basin](/documentation/edops_schema_basin.json),
      [scope=area](/documentation/edops_schema_area.json)
    """
    if level not in (6, 8):
        raise HTTPException(status_code=400, detail=f"Basin level {level} not available; supported levels: 6, 8")

    requested_bands = set(bands.upper().replace(",", "").replace(" ", ""))

    if "T" in requested_bands and (from_year is None or to_year is None):
        raise HTTPException(status_code=422, detail="Band T requires a timespan (from_year, to_year)")
    if "T" in requested_bands and from_year > to_year:
        raise HTTPException(status_code=422, detail="Band T: from_year must not be after to_year")

    # v0.4: buffer/area's Band T explodes into one row per HYDE-epoch/LMR-year per member
    # basin -- a genuine multi-year range is a real DoS-scale payload for these scopes (a
    # 250-year span on a 5-basin buffer alone produced 792 rows, 66k+ lines), unlike
    # scope=basin, whose Band T is a compact per-basin time series. Restricting these two
    # scopes to a single year sidesteps the explosion without touching the engine's row
    # representation. Karl, 2026-09-14: "if buffer or area, and T is in bands, require a year."
    if "T" in requested_bands and scope in ("buffer", "area") and from_year != to_year:
        raise HTTPException(
            status_code=422,
            detail=f"scope={scope}: Band T requires a single year (from_year == to_year), not a range",
        )

    if scope == "buffer":
        missing = [p for p, v in [("lat", lat), ("lon", lon), ("radius_km", radius_km)] if v is None]
        if missing:
            raise HTTPException(status_code=422, detail=f"scope=buffer requires: {', '.join(missing)}")
        band_t_from = from_year if "T" in requested_bands else None
        band_t_to = to_year if "T" in requested_bands else None
        conn = db_connect()
        try:
            result = areal_signature(
                lat, lon, radius_km, conn,
                level=level, bands=sorted(requested_bands),
                from_year=band_t_from, to_year=band_t_to,
                include_detail=detail,
            )
        except BandTTimeLimit as e:
            raise HTTPException(status_code=504, detail=e.message)
        finally:
            conn.close()

        query: Dict[str, Any] = {
            "lat": lat, "lon": lon, "radius_km": radius_km,
            "bands": bands.upper(), "level": level,
        }
        if from_year is not None:
            query["from_year"] = from_year
        if to_year is not None:
            query["to_year"] = to_year
        # scope/bands/temporal are engine-payload fields that duplicate meta.query in
        # another form (Karl, 2026-09-14: "duplicated at top level... scope should be in
        # meta"); fold scope's non-duplicated remainder into meta.scope, drop the rest.
        meta_scope = _fold_scope_into_meta(result.pop("scope"), query)
        result.pop("bands", None)
        result.pop("temporal", None)
        # "rows" -> "variables" (Karl, 2026-09-14): route-level rename only -- engine.py's
        # assemble_payload() and /api/areas (which returns it unmodified) still say "rows".
        result["variables"] = result.pop("rows")
        result["meta"] = {
            "signature_version": SIGNATURE_VERSION,
            "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "query": query,
            "scope": meta_scope,
            "data_sources": _data_sources_block(level),
        }
        return result

    if scope == "area":
        if geom_wkt is None:
            raise HTTPException(status_code=422, detail="scope=area requires: geom_wkt")
        if not re.match(r"^\s*(POLYGON|MULTIPOLYGON)\s*\(", geom_wkt, re.IGNORECASE):
            raise HTTPException(
                status_code=422,
                detail="geom_wkt must be a POLYGON or MULTIPOLYGON",
            )
        band_t_from = from_year if "T" in requested_bands else None
        band_t_to = to_year if "T" in requested_bands else None
        conn = db_connect()
        try:
            result = areal_signature_polygon(
                geom_wkt, conn,
                level=level, bands=sorted(requested_bands),
                from_year=band_t_from, to_year=band_t_to,
                include_detail=detail,
                scope_type="area",
            )
        except BandTTimeLimit as e:
            raise HTTPException(status_code=504, detail=e.message)
        finally:
            conn.close()

        query = {"geom_wkt": geom_wkt, "bands": bands.upper(), "level": level}
        if from_year is not None:
            query["from_year"] = from_year
        if to_year is not None:
            query["to_year"] = to_year
        meta_scope = _fold_scope_into_meta(result.pop("scope"), query)
        result.pop("bands", None)
        result.pop("temporal", None)
        result["variables"] = result.pop("rows")
        result["meta"] = {
            "signature_version": SIGNATURE_VERSION,
            "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "query": query,
            "scope": meta_scope,
            "data_sources": _data_sources_block(level),
        }
        return result

    if scope != "basin":
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported scope '{scope}'. Supported: basin, buffer, area",
        )

    missing = [p for p, v in [("lat", lat), ("lon", lon)] if v is None]
    if missing:
        raise HTTPException(status_code=422, detail=f"scope=basin requires: {', '.join(missing)}")

    conn = db_connect()
    try:
        lat, lon, moved = resolve_point(lat, lon, level, conn)
    finally:
        conn.close()
    sig = get_signature(lat=lat, lon=lon, level=level, flat=flat)
    if sig is None:
        raise NoBasinsError("No basin covers this point", reason="no_basin_nearby")
    if moved:
        sig["point_moved"] = moved

    # Filter signature_bands to requested bands
    if sig.get("signature_bands"):
        sig["signature_bands"] = {k: v for k, v in sig["signature_bands"].items() if k in requested_bands}

    # Band T: temporal enrichment — stored in signature_bands["T"]. from_year/to_year are
    # guaranteed present here -- the top-of-function check already 422'd otherwise.
    if "T" in requested_bands:
        temporal = get_temporal_context(lat=lat, lon=lon, year_start=from_year, year_end=to_year)
        if "error" in temporal:
            band_t = {"_status": "error", "_note": temporal["error"]}
        else:
            temporal["_status"] = "ok"
            band_t = temporal

        hyde = get_hyde_land_use(lat=lat, lon=lon, from_year=from_year, to_year=to_year, level=level)
        band_t["hyde_land_use"] = hyde

        geda_block, geda_decision, geda_note = _geda_for_basin(lat, lon, level, from_year, to_year)
        if geda_block is not None:
            band_t["geda_scpdsi"] = geda_block

        lbda_block, lbda_decision, lbda_note = _lbda_for_basin(lat, lon, level, from_year, to_year)
        if lbda_block is not None:
            band_t["lbda_pmdi"] = lbda_block

        if flat:
            sig["temporal"] = band_t
        else:
            sig.setdefault("signature_bands", {})["T"] = band_t

    # F8.5: Qualifying notes for BCE queries on epoch-sensitive bands.
    # Bands C and D are sourced from contemporary datasets and do not represent
    # conditions at the query epoch. The bands are returned as requested — users
    # may want contemporary baselines for comparison — but the note discloses
    # the limitation. Design principle: notes inform, they do not gatekeep.
    if from_year is not None and from_year < 0:
        band_c = sig.get("signature_bands", {}).get("C")
        if band_c is not None:
            band_c["_note"] = [
                "Band C reflects contemporary climatology (WorldClim ~1970–2000 CE). "
                "No paleoclimate reconstruction is available for BCE queries; "
                "these values describe present-day conditions at this location, "
                "not conditions at the requested epoch."
            ]
        band_d = sig.get("signature_bands", {}).get("D")
        if band_d is not None:
            band_d["_note"] = [
                "Band D reflects contemporary land use and demographic data "
                "(EarthStat ~2000 CE, human footprint 2009 CE, GDP contemporary). "
                "These values do not represent conditions at the requested epoch."
            ]

    # Inject meta block — query context, data sources, versioning
    query: Dict[str, Any] = {"lat": lat, "lon": lon, "bands": bands.upper(), "level": level}
    if from_year is not None:
        query["from_year"] = from_year
    if to_year is not None:
        query["to_year"] = to_year
    if place_links:
        query["place_links"] = [s.strip() for s in place_links.split(",") if s.strip()]

    sig["meta"] = {
        "signature_version": SIGNATURE_VERSION,
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "query": query,
        "scope": {
            "type": "containing_basin",
            "basin_level": level,
        },
        "data_sources": _data_sources_block(level),
    }

    # `sources` block: what this response drew on. LMR and eVolv2k are judged by the registry from the span; HYDE
    # from what the route returned (it gives only the steps inside the span, so none means "no step inside the span").
    used = ["basinatlas_v1"]
    elevation = {"opentopodata": "opentopodata_mapzen", "open-meteo": "open_meteo_elevation"}.get(sig.get("elev_source"))
    if elevation:
        used.append(elevation)
    decisions, notes = [], {}
    if "T" in requested_bands:
        n_epochs = (band_t.get("hyde_land_use") or {}).get("n_epochs", 0)
        decisions = [
            Decision("hyde_3_5", n_epochs > 0, None if n_epochs else "outside_span"),
            source_registry.check("lmr_v2_1", span=(from_year, to_year)),
            source_registry.check("evolv2k_v4", span=(from_year, to_year)),
            geda_decision,
            lbda_decision,
        ]
        if not n_epochs:
            notes["hyde_3_5"] = "no step inside the span"
        if geda_note:
            notes["geda"] = geda_note
        if lbda_note:
            notes["lbda_v3"] = lbda_note
    sig["sources"] = source_registry.sources_block(decisions, used=used, notes=notes)

    return sig


# -----------------------
# Explorer: codebook metadata — shared by /explorer/values (here) and the
# Explorer-only routes (variables/categorical/lisa/scatter) still in routes.py
# -----------------------

_CODEBOOK_FIELDS = [
    "schema_key", "friendly_name", "band", "dimension", "type", "units",
    "s_u", "status", "typology_cluster", "basin08_col_s", "basin08_col_u",
    "high_r_partner", "position_method", "position_notes", "historical_validity",
    "informative_or_degenerate",
]

_variable_cache: List[Dict] = []

def _load_variables() -> List[Dict]:
    global _variable_cache
    if _variable_cache:
        return _variable_cache
    import csv
    cb_path = Path(__file__).resolve().parents[2] / "documentation" / "EDOPS_variable_catalog_v0.4.tsv"
    if not cb_path.exists():
        return []
    rows = []
    with cb_path.open(newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            band = row.get("band", "")
            if not band or band == "output":
                continue
            rec = {k: (row.get(k) or None) for k in _CODEBOOK_FIELDS}
            col_s = rec.get("basin08_col_s") or ""
            # monthly_series: range notation ending in s01..s12 (12-month seasonal columns)
            is_monthly = col_s.endswith("s01..s12")
            rec["monthly_series"] = is_monthly
            # queryable = has a single DB column, OR is a monthly series (column resolved per month)
            # Band T subsystem: lmr | evolv2k | hyde (drives Explorer rendering mode)
            key = rec.get("schema_key") or ""
            if key.startswith("lmr_"):
                rec["t_subsystem"] = "lmr"
            elif key.startswith("evolv2k_"):
                rec["t_subsystem"] = "evolv2k"
            elif key.startswith("hyde_"):
                rec["t_subsystem"] = "hyde"
            else:
                rec["t_subsystem"] = None
            is_band_t_active = (
                rec.get("band") == "T" and
                rec.get("status") == "implemented" and
                rec.get("t_subsystem") is not None
            )
            rec["queryable"] = (bool(col_s) and (".." not in col_s or is_monthly)) or is_band_t_active
            rows.append(rec)
    # Second pass: hide _id vars whose _name or _code partner exists in the same codebook
    all_keys = {r["schema_key"] for r in rows}
    for rec in rows:
        key = rec.get("schema_key") or ""
        if key.endswith("_id"):
            base = key[:-3]
            rec["hide_in_explorer"] = (base + "_name" in all_keys) or (base + "_code" in all_keys)
        else:
            rec["hide_in_explorer"] = False
    _variable_cache = rows
    return rows


def _parse_bbox(bbox: Optional[str]) -> Optional[Tuple[float, float, float, float]]:
    """'w,s,e,n' -> (w, s, e, n), or None. 400 on malformed/degenerate/out-of-range.

    Shared by /explorer/values and /explorer/categorical to scope a query to a
    lon/lat envelope (WHERE geom && ST_MakeEnvelope). No bbox = unchanged global.
    """
    if not bbox:
        return None
    try:
        w, s, e, n = (float(x) for x in bbox.split(","))
    except ValueError:
        raise HTTPException(status_code=400, detail="bbox must be 'w,s,e,n'")
    if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
        raise HTTPException(status_code=400, detail="bbox out of range or degenerate")
    return w, s, e, n


@router.get("/explorer/values", include_in_schema=False)
def explorer_values(var: str, level: int = 6, su: str = "s", month: Optional[int] = None,
                    bbox: Optional[str] = None):
    """Return flat {hybas_id: value} dict + summary stats for one variable at one level.

    su: 's' = local (basin08_col_s), 'u' = upstream (basin08_col_u),
        'delta' = s minus u (diverging render regardless of var type).
    month: 1–12 for monthly-series variables (temperature_monthly, precipitation_monthly).
    NoData (-9999) masked to null. Temperature cols (tmp_dc_*) divided by 10 (°C×10→°C).
    Response: {meta: {...}, values: {hybas_id: value|null, ...}}
    """
    cb = _load_variables()
    row = next((r for r in cb if r["schema_key"] == var), None)
    if not row:
        raise HTTPException(status_code=404, detail=f"Variable '{var}' not found")

    col_s = row.get("basin08_col_s")
    col_u = row.get("basin08_col_u")

    # Resolve monthly-series column: 'tmp_dc_s01..s12' + month=3 → 'tmp_dc_s03'
    if row.get("monthly_series"):
        if month is None:
            month = 1
        if not (1 <= month <= 12):
            raise HTTPException(status_code=400, detail="month must be 1–12")
        prefix = col_s.split("..")[0][:-2]   # 'tmp_dc_s01..s12' → 'tmp_dc_s'
        col_s = f"{prefix}{month:02d}"        # → 'tmp_dc_s03'
        su = "s"  # monthly vars have no upstream

    if su not in ("s", "u", "delta"):
        raise HTTPException(status_code=400, detail="su must be 's', 'u', or 'delta'")
    if su == "s" and not col_s:
        raise HTTPException(status_code=400, detail=f"'{var}' has no local column")
    if su == "u" and not col_u:
        raise HTTPException(status_code=400, detail=f"'{var}' has no upstream column")
    if su == "delta" and not (col_s and col_u):
        raise HTTPException(status_code=400, detail=f"'{var}' requires both s and u columns for delta")
    if level not in (6, 8):
        raise HTTPException(status_code=400, detail="level must be 6 or 8")

    basin_table = "basin06" if level == 6 else "basin08"
    tol = 0.01 if level == 6 else 0.05
    NODATA = -9999

    # tmp_dc_ (temperature), slp_dg_ (slope), and sgr_dk_ (stream gradient) are all stored
    # ×10 in basin06/basin08 -- same correction signature.py's persist views apply, needed
    # again here since this route reads the base tables directly, not those views.
    SCALED_10X_PREFIXES = ("tmp_dc_", "slp_dg_", "sgr_dk_")

    def _col_expr(col: str) -> str:
        # col names come from the codebook (server-controlled), not user input
        base = f"CASE WHEN {col} = {NODATA} THEN NULL ELSE {col}::float END"
        if col.startswith(SCALED_10X_PREFIXES):
            base = f"CASE WHEN {col} = {NODATA} THEN NULL ELSE ({col}::float / 10.0) END"
        return base

    if su == "delta":
        scale = "/ 10.0" if col_s.startswith(SCALED_10X_PREFIXES) else ""
        val_expr = (
            f"CASE WHEN {col_s} = {NODATA} OR {col_u} = {NODATA} THEN NULL "
            f"ELSE (({col_s}::float - {col_u}::float){scale}) END"
        )
    elif su == "u":
        val_expr = _col_expr(col_u)
    else:
        val_expr = _col_expr(col_s)

    env = _parse_bbox(bbox)   # raises 400 on malformed — keep outside the try's 500 wrap
    # bbox trims the returned {hybas_id: value} payload only. Stats (meta) — and so
    # the choropleth ramp domain — are ALWAYS global: "wet in Africa" is read against
    # wetness everywhere, same as Explorer.
    try:
        stats, values = _explorer_values_query(basin_table, val_expr, env)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    meta = {"var": var, "su": su, "level": level,
            "var_type": row.get("type"), "units": row.get("units") or "",
            "s_u": row.get("s_u"), **stats}
    return {"meta": meta, "values": values}


# Deterministic on (basin_table, val_expr, env) — that triple fully specifies the SQL
# and so the result. Cached in-process to spare the ~1.3 s wide-table scan on repeat
# hits (L8 is 190 k rows). maxsize small: an L8 payload is ~4 MB of dict per entry,
# and this is per-worker. nginx proxy_cache supersedes this once configured.
# The returned dict is the cached object itself — callers must not mutate it.
@lru_cache(maxsize=8)
def _explorer_values_query(basin_table: str, val_expr: str,
                           env: Optional[Tuple[float, float, float, float]]):
    in_bbox = "geom && ST_MakeEnvelope(%s, %s, %s, %s, 4326)" if env else "TRUE"
    conn = db_connect()
    try:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT hybas_id, {val_expr} AS value, {in_bbox} AS in_bbox
                FROM public.{basin_table}
                ORDER BY hybas_id
            """, env if env else None)
            rows = cur.fetchall()
    finally:
        conn.close()

    valid = sorted(r[1] for r in rows if r[1] is not None)   # global, ascending
    n_total = len(rows)
    n_valid = len(valid)
    if n_valid:
        def _pct(p): return round(valid[int(p / 100 * (n_valid - 1))], 5)
        mid = n_valid // 2
        median = valid[mid] if n_valid % 2 else (valid[mid - 1] + valid[mid]) / 2
        stats = {
            "n_total": n_total,
            "n_valid": n_valid,
            "zero_fraction": round((bisect_right(valid, 0) - bisect_left(valid, 0)) / n_valid, 5),
            "min":    round(valid[0], 5),
            "max":    round(valid[-1], 5),
            "mean":   round(math.fsum(valid) / n_valid, 5),   # float, not statistics.mean's exact Fraction
            "median": round(median, 5),
            "p10": _pct(10), "p25": _pct(25),
            "p75": _pct(75), "p90": _pct(90),
        }
    else:
        stats = {"n_total": n_total, "n_valid": 0}

    values = {int(r[0]): r[1] for r in rows if r[2]}   # bbox-scoped payload
    return stats, values


# -----------------------
# HYDE epoch-max metadata — shared by Cliopatria's /explorer/hyde-epoch-max
# and Sandbox's /hyde/values (still in routes.py)
# -----------------------

_HYDE_EPOCH_RANGES = {
    1: (-10000, -4000),
    2: (-3000,  -1000),
    3: (0,          0),
    4: (100,     1000),
    5: (1100,    1700),
    6: (1710,    1900),
    7: (1910,    2025),
}
_HYDE_SAFE_VARS = {"cropland", "grazing", "pasture", "rangeland"}

# Sidecar written by precompute_hyde_tiles.py; maps {var: {"epoch_N": p99_fraction}}.
# Loaded once on first request; guarantees legend values match the baked tile vmax.
_HYDE_EPOCH_MAXES_PATH = (
    Path(__file__).resolve().parents[2] / "app" / "static" / "explorer" / "hyde_epoch_maxes.json"
)
_hyde_epoch_maxes_cache: dict | None = None


def _load_hyde_epoch_maxes() -> dict:
    global _hyde_epoch_maxes_cache
    if _hyde_epoch_maxes_cache is None and _HYDE_EPOCH_MAXES_PATH.exists():
        with open(_HYDE_EPOCH_MAXES_PATH) as f:
            _hyde_epoch_maxes_cache = json.load(f)
    return _hyde_epoch_maxes_cache or {}


# -----------------------
# Cliopatria polities — shared search/slices/geom (period/period-years/seshat
# are Cliopatria-viewer-only, see routes_cliopatria.py)
# -----------------------

@router.get("/polity/search", include_in_schema=False)
def polity_search(q: str = "", year: Optional[int] = None):
    """Autocomplete search over leaf polity names. Returns name + slice count."""
    if len(q) < 2:
        return []
    sql = """
        SELECT name, MIN(fromyear) AS first, MAX(toyear) AS last, COUNT(*) AS slices
        FROM gaz.clio_polities
        WHERE NOT is_component AND name ILIKE %(pattern)s
    """
    params: Dict[str, Any] = {"pattern": f"%{q}%"}
    if year is not None:
        sql += " AND fromyear <= %(year)s AND toyear >= %(year)s"
        params["year"] = year
    sql += " GROUP BY name ORDER BY name LIMIT 40"
    try:
        conn = db_connect()
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if "conn" in locals():
            conn.close()
    return [
        {"name": r[0], "first": r[1], "last": r[2], "slices": r[3]}
        for r in rows
    ]


@router.get("/polity/slices", include_in_schema=False)
def polity_slices(name: str):
    """All time slices for a named leaf polity (no geometry).
    Includes geom_hash and geom_group for client-side history tracking."""
    sql = """
        WITH base AS (
            SELECT id, fromyear, toyear, area, seshatid, invalid_source_geom,
                   memberof, components,
                   MD5(ST_AsBinary(geom)) AS geom_hash
            FROM gaz.clio_polities
            WHERE name = %(name)s AND NOT is_component
        ),
        with_prev AS (
            SELECT *, LAG(geom_hash) OVER (ORDER BY fromyear) AS prev_hash
            FROM base
        ),
        with_change AS (
            SELECT *,
                CASE WHEN geom_hash IS DISTINCT FROM prev_hash THEN 1 ELSE 0 END AS is_new
            FROM with_prev
        )
        SELECT id, fromyear, toyear, area, seshatid, invalid_source_geom,
               memberof, components, geom_hash,
               SUM(is_new) OVER (ORDER BY fromyear ROWS UNBOUNDED PRECEDING)::int AS geom_group
        FROM with_change
        ORDER BY fromyear
    """
    try:
        conn = db_connect()
        with conn.cursor() as cur:
            cur.execute(sql, {"name": name})
            rows = cur.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if "conn" in locals():
            conn.close()
    if not rows:
        raise HTTPException(status_code=404, detail=f"Polity '{name}' not found")
    return [
        {
            "id":                  r[0],
            "fromyear":            r[1],
            "toyear":              r[2],
            "area_km2":            round(r[3], 1) if r[3] else None,
            "seshatid":            r[4],
            "invalid_source_geom": r[5],
            "memberof":            r[6],
            "components":          r[7],
            "geom_hash":           r[8],
            "geom_group":          r[9],
        }
        for r in rows
    ]


@router.get("/polity/geom", include_in_schema=False)
def polity_geom(id: int):
    """GeoJSON Feature for a single polity slice by row id."""
    sql = """
        SELECT name, fromyear, toyear, area, seshatid,
               invalid_source_geom, memberof,
               ST_AsGeoJSON(geom, 6)::json AS geometry
        FROM gaz.clio_polities
        WHERE id = %(id)s
    """
    try:
        conn = db_connect()
        with conn.cursor() as cur:
            cur.execute(sql, {"id": id})
            r = cur.fetchone()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if "conn" in locals():
            conn.close()
    if not r:
        raise HTTPException(status_code=404, detail=f"Slice id {id} not found")
    return {
        "type": "Feature",
        "properties": {
            "id":                  id,
            "name":                r[0],
            "fromyear":            r[1],
            "toyear":              r[2],
            "area_km2":            round(r[3], 1) if r[3] else None,
            "seshatid":            r[4],
            "invalid_source_geom": r[5],
            "memberof":            r[6],
        },
        "geometry": r[7],
    }


# -----------------------
# /clio -- Cliopatria-polity consolidation, Section 1 (WO_public-api-reshape.md).
# Additive only: the three routes below delegate to the existing /polity/* functions
# above (byte-identical behavior, zero duplication, zero risk of drift) plus one new
# helper for the WKT form nothing live calls yet. Nothing existing is modified. Wiring
# these into the signature-fetch path (replacing areas()'s independent name+year lookup)
# is Section 2 -- not started.
# -----------------------

def _clio_resolve_geom_wkt(slice_id: int) -> Optional[str]:
    """A polity slice's geometry as WKT, by its own row id -- for feeding an engine call
    (areal_signature_polygon) once Section 2 wires this in. Not called by anything yet.
    Returns None if the id doesn't exist (caller's job to 404)."""
    sql = "SELECT ST_AsText(geom) FROM gaz.clio_polities WHERE id = %(id)s"
    try:
        conn = db_connect()
        with conn.cursor() as cur:
            cur.execute(sql, {"id": slice_id})
            r = cur.fetchone()
    finally:
        if "conn" in locals():
            conn.close()
    return r[0] if r else None


@router.get("/clio/search", include_in_schema=False)
def clio_search(q: str = "", year: Optional[int] = None):
    """Same as /polity/search -- delegates directly, not a reimplementation."""
    return polity_search(q=q, year=year)


@router.get("/clio/slices", include_in_schema=False)
def clio_slices(name: str):
    """Same as /polity/slices -- delegates directly, not a reimplementation."""
    return polity_slices(name=name)


@router.get("/clio/geom", include_in_schema=False)
def clio_geom(id: int):
    """Same as /polity/geom -- delegates directly, not a reimplementation."""
    return polity_geom(id=id)
