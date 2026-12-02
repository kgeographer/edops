"""
EDOPS Areas Engine — promoted primitives (WO1 + WO2 + WO3) and aggregation blocks.

Bottom-of-stack pieces (WO1):
  resolve_buffer    — point + radius → weighted basin set (was inline in step1/step2)
  weighted_quantile — weighted quantile primitive (was duplicated in step3/step3b)
  diff_output       — regression harness: compare engine output to a reference

Catalog layer (WO11a):
  load_catalog      — reads codebook TSV → meta_df (build-once startup layer)
                      rows: sourced (has DB col) + derived (no DB col, branch-synthesized)

Attachment pass (WO2):
  attach_values     — basin set + meta_df → (matrix_df, class_id_df, raw_df)
                      skips derived rows (no DB col to attach)

  Private SQL builders (call via attach_values):
  _parse_zf, _val_expr, rank_expr, two_pass_sql

Dispatch (WO3):
  dispatch_variable — (typology_cluster, kind) → block label
                      caller skips derived rows before invoking
"""

import math
import os
import time
import warnings
from dataclasses import dataclass
from typing import NamedTuple, Optional
import geopandas as gpd
from scripts.edop.areas import source_registry
import numpy as np
import pandas as pd
from psycopg import errors as pg_errors, sql

# psycopg3 connections work fine with pd.read_sql; suppress the SQLAlchemy nag
warnings.filterwarnings(
    'ignore',
    message='pandas only supports SQLAlchemy connectable',
    category=UserWarning,
)


_N_HIST_BINS             = 20
_LOW_RES_CELL_THRESHOLD  = 5    # w_eff below which histogram is flagged low_resolution
_LOW_RES_BASIN_THRESHOLD = 3    # n_units below which basin histogram is flagged


class NoBasinsError(LookupError):
    """A query resolved to no basins (BasinATLAS has no coverage there); routes return 404 with `reason`
    ('no_basin_nearby' for a point, 'no_basin_in_buffer' / 'no_basin_in_area' for a buffer or polygon)
    and, for a point, `nearest_basin_km`."""

    def __init__(self, message, reason='no_basin', nearest_basin_km=None):
        super().__init__(message)
        self.reason = reason
        self.nearest_basin_km = nearest_basin_km


# Time limit on the HYDE part of Band T (the only slow source: cells x steps). The page's own gate keeps its estimate under 5 s;
# this is the guarantee behind it, for the Dashboard and the public API alike. Seconds; set EDOPS_BAND_T_TIME_LIMIT_S to change.
BAND_T_TIME_LIMIT_S = float(os.environ.get('EDOPS_BAND_T_TIME_LIMIT_S', '20'))


class BandTTimeLimit(RuntimeError):
    """Band T's HYDE query or reduction ran past BAND_T_TIME_LIMIT_S and was stopped; routes return 504 with message."""

    def __init__(self, limit_s):
        self.limit_s = limit_s
        self.message = (f"Band T stopped at the server's time limit ({limit_s:g} s). "
                        "Untick T, or choose a smaller area or a shorter span.")
        super().__init__(self.message)


def resolve_buffer(lat, lon, radius_km, level, conn, epsilon=0.001):
    """
    Buffer resolver: point + radius → weighted basin set.

    weight = fraction of buffer area covered by each basin (geography-accurate).
    Slivers below epsilon are dropped. Open-water shortfall (1 − Σweight) is
    reported by callers, not renormalized here. hybas_id is always int64.

    Parameters
    ----------
    lat, lon   : float — WGS-84 coordinates
    radius_km  : float — buffer radius in km
    level      : str   — '06' or '08'
    conn       : psycopg3 connection
    epsilon    : float — sliver threshold (fraction of buffer area)

    Returns
    -------
    DataFrame with columns [hybas_id (int64), weight], ordered by weight DESC.
    """
    radius_m = radius_km * 1000
    table    = f'public.basin{level}'

    sql = f"""
    WITH pt AS (
        SELECT ST_SetSRID(ST_MakePoint({lon}, {lat}), 4326)::geography AS pt_geog
    ),
    buf AS (
        SELECT ST_Buffer(pt_geog, {radius_m}) AS buf_geog,
               ST_Area(ST_Buffer(pt_geog, {radius_m})) AS buf_area_m2
        FROM pt
    ),
    candidates AS (
        SELECT b.hybas_id,
               ST_Area(ST_Intersection(b.geog, buf.buf_geog)) AS overlap_m2,
               buf.buf_area_m2
        FROM {table} b, buf
        WHERE ST_Intersects(b.geog, buf.buf_geog)
    )
    SELECT hybas_id,
           overlap_m2 / buf_area_m2 AS weight
    FROM candidates
    WHERE overlap_m2 / buf_area_m2 >= {epsilon}
    ORDER BY weight DESC
    """

    df = pd.read_sql(sql, conn)
    if df.empty:
        raise NoBasinsError('No basins fall within this buffer', reason='no_basin_in_buffer')
    df['hybas_id'] = df['hybas_id'].astype('int64')
    return df


def resolve_polygon(geom_wkt, level, conn, epsilon=0.0):
    """
    Polygon resolver: WKT geometry → weighted basin set.

    weight = overlap_area / polity_area (geography-accurate; same convention as
    resolve_buffer's overlap/buffer_area). basin_in_polity_fraction = overlap_area
    / basin_area — records how much of each basin falls inside the polygon; used
    for the marginal-exposure diagnostic. Basins below epsilon are dropped.

    Parameters
    ----------
    geom_wkt : str   — WKT polygon (SRID 4326)
    level    : str   — '06' or '08'
    conn     : psycopg3 connection
    epsilon  : float — minimum weight threshold (fraction of polygon area)

    Returns
    -------
    DataFrame with columns [hybas_id (int64), weight,
                             basin_in_polity_fraction, overlap_area_km2],
    ordered by weight DESC.
    """
    table = f'public.basin{level}'
    sql = f"""
    WITH polity AS (
        SELECT  ST_GeomFromText(%s, 4326)                           AS geom,
                ST_Area(ST_GeomFromText(%s, 4326)::geography)       AS area_m2
    ),
    intersections AS (
        SELECT  b.hybas_id,
                ST_Area(ST_Intersection(b.geom, p.geom)::geography) AS overlap_m2,
                ST_Area(b.geog)                                       AS basin_area_m2
        FROM    {table} b, polity p
        WHERE   ST_Intersects(b.geom, p.geom)
    )
    SELECT  i.hybas_id,
            i.overlap_m2 / p.area_m2                AS weight,
            i.overlap_m2 / i.basin_area_m2          AS basin_in_polity_fraction,
            ROUND((i.overlap_m2 / 1e6)::numeric, 2) AS overlap_area_km2
    FROM    intersections i, polity p
    WHERE   i.overlap_m2 / p.area_m2 >= {epsilon}
    ORDER BY weight DESC
    """
    cur  = conn.execute(sql, (geom_wkt, geom_wkt))
    cols = [d[0] for d in cur.description]
    df   = pd.DataFrame(cur.fetchall(), columns=cols)
    df['hybas_id'] = df['hybas_id'].astype('int64')
    return df


def resolve_polity(polity_name, year, level, conn, epsilon=0.0):
    """
    Polity resolver: Cliopatria name + year → (geom_wkt, basin_set, polity_meta).

    Looks up the Cliopatria row where name = polity_name AND fromyear ≤ year ≤ toyear,
    extracts the geometry, and delegates basin resolution to resolve_polygon.

    Raises ValueError if no row matches. If multiple rows match (shouldn't happen —
    phases don't overlap), picks the narrowest temporal span.

    Parameters
    ----------
    polity_name : str  — exact Cliopatria name (gaz.clio_polities.name)
    year        : int  — year CE; must fall within fromyear..toyear of some row
    level       : int  — 6 or 8
    conn        : psycopg3 connection
    epsilon     : float — passed through to resolve_polygon

    Returns
    -------
    (geom_wkt: str, basin_set: DataFrame, polity_meta: dict)
    polity_meta keys: id, name, fromyear, toyear, year
    """
    sql = """
    SELECT id, name, fromyear, toyear, ST_AsText(geom) AS geom_wkt
    FROM gaz.clio_polities
    WHERE name = %s AND fromyear <= %s AND toyear >= %s
    """
    rows = conn.execute(sql, (polity_name, year, year)).fetchall()
    if len(rows) == 0:
        raise ValueError(f'No polity found: name={polity_name!r}, year={year}')
    if len(rows) > 1:
        rows = sorted(rows, key=lambda r: r[3] - r[2])  # narrowest span wins
    r = rows[0]
    polity_meta = {
        'id': int(r[0]), 'name': r[1],
        'fromyear': int(r[2]), 'toyear': int(r[3]), 'year': year,
    }
    geom_wkt  = r[4]
    level_str = f'{level:02d}'
    basin_set = resolve_polygon(geom_wkt, level_str, conn, epsilon=epsilon)
    return geom_wkt, basin_set, polity_meta


def resolve_crosswalk(polity_id, level, conn, epsilon=0.0001):
    """
    Crosswalk resolver: polity_id → weighted basin set from pre-built table.

    Fast path for L08 polity signatures — replaces live ST_Intersection (~50 ms
    vs 3–10 s). Returns same schema as resolve_polygon. Empty DataFrame if the
    polity is not in the crosswalk (island/oceanic polities with no L08 basins).
    Only meaningful at level 8; returns empty DataFrame for other levels.
    """
    if level != 8:
        return pd.DataFrame(
            columns=['hybas_id', 'weight', 'basin_in_polity_fraction', 'overlap_area_km2']
        )
    sql = """
    SELECT hybas_id,
           weight,
           basin_in_polity_frac AS basin_in_polity_fraction,
           overlap_km2          AS overlap_area_km2
    FROM   temporal.polity_basin08_crosswalk
    WHERE  polity_id = %s
      AND  weight >= %s
    ORDER  BY weight DESC
    """
    cur  = conn.execute(sql, (polity_id, epsilon))
    cols = [d[0] for d in cur.description]
    df   = pd.DataFrame(cur.fetchall(), columns=cols)
    df['hybas_id'] = df['hybas_id'].astype('int64')
    return df


def weighted_quantile(scores, weights, q):
    """
    Weighted quantile via sorted cumulative weights + linear interpolation.

    Parameters
    ----------
    scores  : array-like of float
    weights : array-like of float (need not sum to 1; normalized internally)
    q       : float in [0, 1]

    Returns
    -------
    float
    """
    scores  = np.asarray(scores,  dtype=float)
    weights = np.asarray(weights, dtype=float)
    idx  = np.argsort(scores)
    sv   = scores[idx]
    sw   = weights[idx]
    cumw = np.cumsum(sw)
    cumw /= cumw[-1]
    return float(np.interp(q, cumw, sv))


def _weighted_histogram(values, raw_weights, unit_type, n_bins=_N_HIST_BINS):
    """
    Weighted histogram for the distribution detail block.

    values      : array-like float — per-unit scores (basin) or native values (cells)
    raw_weights : array-like float — fractional coverage (cells: overlap/area;
                  basins: area-weight). Normalized internally.
    unit_type   : 'basin' | 'hyde_cell' | 'lmr_cell' | 'geda_cell' | 'lbda_cell'
    n_bins      : fixed count; keeps payload bounded regardless of unit count

    Temporal stamp fields (resolver_year, band_t_from, band_t_to) are added by
    the caller after this returns so the function stays substrate-agnostic.

    Returns None if no valid units.
    """
    v = np.asarray(values,      dtype=float)
    w = np.asarray(raw_weights, dtype=float)
    mask = np.isfinite(v) & np.isfinite(w) & (w > 0)
    v, w = v[mask], w[mask]
    if len(v) == 0:
        return None

    w_eff  = float(w.sum())
    w_norm = w / w_eff
    n      = int(len(v))
    mean_  = float(np.dot(v, w_norm))

    vmin, vmax = float(v.min()), float(v.max())
    edges = (np.linspace(vmin - 0.5, vmin + 0.5, n_bins + 1)
             if vmax == vmin else np.linspace(vmin, vmax, n_bins + 1))

    bin_idx = np.clip(np.digitize(v, edges[1:-1]), 0, n_bins - 1)
    bin_w   = np.zeros(n_bins)
    for i, ww in zip(bin_idx, w_norm):
        bin_w[i] += ww

    low_res = (w_eff < _LOW_RES_CELL_THRESHOLD) if unit_type != 'basin' \
              else (n < _LOW_RES_BASIN_THRESHOLD)

    return {
        'bins':           [round(float(e), 4) for e in edges],
        'weights':        [round(float(ww), 6) for ww in bin_w],
        'n_units':        n,
        'unit_type':      unit_type,
        'low_resolution': low_res,
        'min':            round(vmin, 4),
        'max':            round(vmax, 4),
        'p10':            round(weighted_quantile(v, w, 0.1), 4),
        'p90':            round(weighted_quantile(v, w, 0.9), 4),
        'mean':           round(mean_, 4),
    }


def diff_output(actual, reference, float_tol=0.01, id_col='hybas_id', label=''):
    """
    Regression harness: compare engine output to a reference DataFrame or TSV path.

    Reports mismatches in row count, column set, and values (float_tol for numerics).
    Returns True if all checks pass. Write it generally — attachment and each
    aggregation branch can diff against their TSVs by passing the relevant id_col.

    Parameters
    ----------
    actual    : DataFrame
    reference : DataFrame or Path/str — TSV read with sep='\\t' if not a DataFrame
    float_tol : float — absolute tolerance for numeric comparisons
    id_col    : str or None — join column; None → positional comparison
    label     : str — report header tag
    """
    if not isinstance(reference, pd.DataFrame):
        dtype = {id_col: 'int64'} if id_col else {}
        reference = pd.read_csv(reference, sep='\t', dtype=dtype)

    tag = f'[{label}] ' if label else ''
    ok  = True

    # Row count
    if len(actual) != len(reference):
        print(f'{tag}FAIL rows: got {len(actual)}, expected {len(reference)}')
        ok = False
    else:
        print(f'{tag}OK   rows: {len(actual)}')

    # Column sets
    a_cols  = set(actual.columns)
    r_cols  = set(reference.columns)
    extra   = a_cols - r_cols
    missing = r_cols - a_cols
    if extra:
        print(f'{tag}WARN extra columns in actual  : {sorted(extra)}')
    if missing:
        print(f'{tag}WARN missing columns in actual: {sorted(missing)}')

    common = sorted(a_cols & r_cols)

    # Align on id_col if present in both
    if id_col and id_col in a_cols and id_col in r_cols:
        a = actual.set_index(id_col)
        r = reference.set_index(id_col)
        only_a = set(a.index) - set(r.index)
        only_r = set(r.index) - set(a.index)
        if only_a or only_r:
            print(f'{tag}FAIL {id_col} mismatch — '
                  f'only in actual: {sorted(only_a)[:5]}, '
                  f'only in ref: {sorted(only_r)[:5]}')
            ok = False
        shared = sorted(set(a.index) & set(r.index))
        a = a.loc[shared]
        r = r.loc[shared]
        check_cols = [c for c in common if c != id_col]
    else:
        a = actual.reset_index(drop=True)
        r = reference.reset_index(drop=True)
        check_cols = common

    for col in check_cols:
        if col not in a.columns or col not in r.columns:
            continue
        try:
            a_num = pd.to_numeric(a[col], errors='raise')
            r_num = pd.to_numeric(r[col], errors='raise')
            max_diff = (a_num - r_num).abs().max()
            if max_diff > float_tol:
                print(f'{tag}FAIL {col}: max_diff={max_diff:.6f} (tol={float_tol})')
                ok = False
        except (ValueError, TypeError):
            # Treat None and NaN as equivalent nulls before string comparison
            a_null  = pd.isna(a[col])
            r_null  = pd.isna(r[col])
            n_null  = int((a_null != r_null).sum())
            mask    = ~a_null & ~r_null
            n_val   = int((a[col][mask].astype(str) != r[col][mask].astype(str)).sum())
            mismatches = n_null + n_val
            if mismatches:
                print(f'{tag}FAIL {col}: {mismatches} string mismatch(es)')
                ok = False

    if ok:
        print(f'{tag}PASS')
    return ok


# ── WO11a: catalog layer ─────────────────────────────────────────────────────

from pathlib import Path as _Path

# endorheic is type='string' in the codebook (3-class integer-coded value 0/1/2)
# but is consumed by aggregate_b4 as a raw integer flag — same as coast_flag
# (type='boolean'). A future catalog 'kind' column would make this explicit.
_FLAG_API_KEYS = frozenset({'endorheic', 'coast_flag'})
_SKIP_API_KEYS = frozenset({'gdp_avg', 'human_dev_idx'})
_SKIP_BANDS    = frozenset({'T', 'output'})

_TYPE_TO_KIND = {
    'float':    'continuous',
    'integer':  'continuous',
    'string':   'categorical',
    'boolean':  'flag',
    'fraction': 'continuous',
}

_CATALOG_PATH = (
    _Path(__file__).resolve().parents[3]
    / 'documentation' / 'EDOPS_variable_catalog_v0.4.tsv'
)


def load_catalog(level=6, codebook_path=None):
    """
    Build-once catalog layer: reads the codebook TSV → meta_df for engine use.

    Two row classes
    ---------------
    Sourced  (source != 'Derived'): have a basin08_col; flowed through
             attach_values and dispatch_variable.
    Derived  (source == 'Derived'): no DB column; synthesized by their branch
             (B4 for outlet_type / coast_fraction; future branches for
             elevation_point, relief_range_m, relief_position).
             Present in meta_df for assembly keying and provenance; attach_values
             and the dispatch loop skip them.

    Parameters
    ----------
    level         : int  — 6 or 8; selects zero_fraction_*_L{level}
    codebook_path : Path or None — defaults to EDOPS_variable_catalog_v0.4.tsv

    Returns
    -------
    DataFrame indexed by api_key; columns:
        schema_key, su, db_col, kind, band, position_method,
        typology_cluster, zero_fraction, derived (bool), units

    Integrity note
    --------------
    The sourced rows exactly reproduce step2_meta.tsv (the frozen notebook output)
    modulo: (a) endorheic.schema_key = 'endorheic' (Karl's 2026-06-24 catalog edit;
    was 'outlet_type' when step2_meta was frozen); (b) the new 'derived' column.
    """
    import csv

    path = codebook_path or _CATALOG_PATH

    zf_s_col = f'zero_fraction_s_L{level}'
    zf_u_col = f'zero_fraction_u_L{level}'

    rows = []

    with open(path, newline='') as fh:
        for rec in csv.DictReader(fh, delimiter='\t'):
            band   = (rec.get('band')   or '').strip()
            status = (rec.get('status') or '').strip()
            source = (rec.get('source') or '').strip()

            if band in _SKIP_BANDS or status != 'implemented':
                continue

            raw_type = (rec.get('type') or '').strip()
            if raw_type == 'object':  # pnv_shares: multi-column variable, no single db_col
                continue

            is_derived = (source == 'Derived')
            schema_key = (rec.get('schema_key')        or '').strip() or None
            tc         = (rec.get('typology_cluster')  or '').strip() or None
            pm         = (rec.get('position_method')   or '').strip() or None
            col_s      = (rec.get('basin08_col_s')     or '').strip() or None
            col_u      = (rec.get('basin08_col_u')     or '').strip() or None
            units      = (rec.get('units')             or '').strip() or None
            fname      = (rec.get('friendly_name')     or '').strip() or None

            def _emit(ak, su, col, zf_raw):
                if not ak or ak in _SKIP_API_KEYS:
                    return
                if not is_derived and not col:
                    # Upstream-only coalesce: sourced row has no _s column but _u exists.
                    # Use the upstream column so the variable still appears in the payload.
                    if su == 's' and col_u:
                        col = col_u
                    else:
                        return
                # Flags first (endorheic: type='string' but raw-integer B4 input).
                # rarity_rank → categorical: the method is chosen specifically for
                # class-membership variables (no intrinsic ordering); covers integer-
                # coded IDs like eco_id / wetland_class that map to text via lu_* views.
                if ak in _FLAG_API_KEYS:
                    kind = 'flag'
                elif pm == 'rarity_rank':
                    kind = 'categorical'
                else:
                    kind = _TYPE_TO_KIND.get(raw_type, 'continuous')
                rows.append({
                    'api_key':          ak,
                    'schema_key':       schema_key,
                    'su':               su,
                    'db_col':           col,
                    'kind':             kind,
                    'band':             band,
                    'position_method':  pm,
                    'typology_cluster': tc,
                    'zero_fraction':    _parse_zf(zf_raw),
                    'derived':          is_derived,
                    'units':            units,
                    'friendly_name':    (fname + ' (upstream)') if (fname and su == 'u') else fname,
                })

            _emit(
                (rec.get('api_key_s') or '').strip(), 's',
                col_s, rec.get(zf_s_col),
            )
            _emit(
                (rec.get('api_key_u') or '').strip(), 'u',
                col_u, rec.get(zf_u_col),
            )

    return pd.DataFrame(rows).set_index('api_key')


# ── WO2: attachment pass ──────────────────────────────────────────────────────


def _parse_zf(v):
    """Return float zero_fraction or None if missing/NaN/non-numeric."""
    try:
        f = float(v)
        return f if not np.isnan(f) else None
    except (TypeError, ValueError):
        return None


def _val_expr(db_col, method):
    """ORDER BY expression inside PERCENT_RANK for a given position_method."""
    if method == 'log_percentile':
        return f"LN(1.0 + GREATEST(0.0, {db_col}::float))"
    return f"{db_col}::float"


def rank_expr(db_col, method, zero_fraction=None, zero_fraction_threshold=0.20):
    """
    Monolithic PERCENT_RANK SQL expression — used only when n_nodata == 0.

    The notebook version read ZERO_FRACTION_THRESHOLD from notebook scope (implicit
    closure). Here it is an explicit parameter so the function is self-contained.
    """
    nodata = f"({db_col} = -9999 OR {db_col} IS NULL)"
    val    = _val_expr(db_col, method)

    if zero_fraction is not None and zero_fraction >= zero_fraction_threshold:
        pos_val = (f"CASE WHEN {nodata} OR {db_col} <= 0 THEN NULL "
                   f"ELSE {val} END")
        return (
            f"CASE WHEN {nodata} THEN NULL "
            f"WHEN {db_col} = 0 THEN 0.0 "
            f"ELSE PERCENT_RANK() OVER ("
            f"PARTITION BY CASE WHEN {db_col} > 0 THEN 1 ELSE 0 END "
            f"ORDER BY {pos_val} NULLS LAST) * 100 END"
        )
    else:
        order_expr = f"CASE WHEN {nodata} THEN NULL ELSE {val} END"
        return (
            f"CASE WHEN {nodata} THEN NULL "
            f"ELSE PERCENT_RANK() OVER (ORDER BY {order_expr} NULLS LAST) * 100 END"
        )


def two_pass_sql(db_col, alias, method, table, ids_clause):
    """
    Filtered-CTE PERCENT_RANK for vars with nodata rows in the basin table.

    Nodata rows (-9999/NULL) are excluded from the ranking population so they
    do not compress valid percentiles. The LEFT JOIN restores the target basin
    rows; nodata values receive NULL score (same as the monolithic form).
    """
    val = _val_expr(db_col, method)
    return f"""
        WITH valid_pop AS (
            SELECT hybas_id, {db_col}
            FROM {table}
            WHERE {db_col} IS NOT NULL AND {db_col} <> -9999
        ),
        ranked AS (
            SELECT hybas_id,
                   PERCENT_RANK() OVER (ORDER BY {val}) * 100 AS score
            FROM valid_pop
        )
        SELECT b.hybas_id,
               CASE WHEN b.{db_col} IS NULL OR b.{db_col} = -9999 THEN NULL
                    ELSE r.score END AS {alias}
        FROM {table} b
        LEFT JOIN ranked r USING (hybas_id)
        WHERE b.hybas_id IN ({ids_clause})
    """


def attach_values(basin_set, meta_df, conn, table, view,
                  zero_fraction_threshold=0.20):
    """
    Attachment pass: basin set + variable metadata → values matrix.

    Produces the three DataFrames Step 3 branches consume:
      matrix_df   — continuous position scores (0–100), categorical text labels,
                    flag raw integers; index hybas_id
      class_id_df — integer class IDs for categorical variables; index hybas_id
      raw_df      — weight + raw values from the view; index hybas_id

    Parameters
    ----------
    basin_set : DataFrame — hybas_id (int64) as index OR as column; weight column
    meta_df   : DataFrame — index api_key; columns kind, db_col, position_method,
                zero_fraction, etc. (built from the catalog by load_catalog — not
                part of this function's scope)
    conn      : psycopg3 connection
    table     : str — raw basin table, e.g. 'public.basin06'
    view      : str — persist view with text labels, e.g. 'public.v_basin06_persist_rev2'
    zero_fraction_threshold : float — threshold for zero-aware PARTITION scoring (0.20)

    Returns
    -------
    (matrix_df, class_id_df, raw_df) — all indexed by hybas_id (int64)

    Locked behaviors preserved
    --------------------------
    - PERCENT_RANK population hygiene: two-pass SQL excludes -9999/NULL rows
    - Zero-aware PARTITION BY for zero_fraction >= threshold (zeros → 0.0 explicitly)
    - Flags emitted as raw integers (coast_flag bool, endorheic 0/1/2)
    - Categoricals as text labels (matrix_df) + integer IDs (class_id_df)
    - gdp_avg / human_dev_idx excluded (must be absent from meta_df at call time)
    - hybas_id always int64

    Implicit-input hazards surfaced (see WO2 report)
    -------------------------------------------------
    - ZERO_FRACTION_THRESHOLD was a notebook-scope closure in rank_expr → explicit param
    - ids_clause derived internally from basin_set.index
    - Catalog loading (_val, _zf helpers, meta_df construction) is NOT part of this
      function; meta_df is caller-supplied (startup-time product in production)
    - level is NOT a parameter: table and view encode the level; meta_df bakes in the
      level-specific zero_fraction column selection
    """
    # Normalize basin_set so hybas_id is the index
    if 'hybas_id' in basin_set.columns:
        basin_set = basin_set.set_index('hybas_id')
    basin_set.index = basin_set.index.astype('int64')

    ids_clause = ', '.join(str(h) for h in basin_set.index)

    # Derived rows have no db_col; skip the DB query pass (produced by their branch)
    if 'derived' in meta_df.columns:
        meta_df = meta_df[~meta_df['derived']]

    cont_vars = meta_df[meta_df['kind'] == 'continuous']
    cat_vars  = meta_df[meta_df['kind'] == 'categorical']
    flag_vars = meta_df[meta_df['kind'] == 'flag']

    # ── Step 1: raw values from view ─────────────────────────────────────────
    raw_all = pd.read_sql(
        f"SELECT * FROM {view} WHERE hybas_id IN ({ids_clause})", conn
    ).set_index('hybas_id')
    raw_all.index = raw_all.index.astype('int64')
    raw_all = raw_all.drop(columns=['geom'], errors='ignore')

    num_cols = raw_all.select_dtypes(include='number').columns
    raw_all[num_cols] = raw_all[num_cols].replace(-9999, np.nan)

    raw_all = basin_set[['weight']].join(raw_all)
    keep_cols = ['weight'] + [k for k in meta_df.index if k in raw_all.columns]
    raw_df = raw_all[keep_cols].copy()

    # ── Step 2: position scores for continuous variables ──────────────────────
    if table == 'public.basin08':
        # Fast path: pre-materialized scores (avoids per-request PERCENT_RANK
        # over 190k rows; build_basin08_scores.py populates this table once).
        avail_cols = {row[0] for row in conn.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_schema = 'public' AND table_name = 'basin08_scores' "
            "AND column_name != 'hybas_id'"
        ).fetchall()}
        fetch_cols = [k for k in cont_vars.index if k in avail_cols]
        if fetch_cols:
            col_str = ', '.join(f'"{k}"' for k in fetch_cols)
            pos_df = (
                pd.read_sql(
                    f"SELECT hybas_id, {col_str} FROM public.basin08_scores "
                    f"WHERE hybas_id IN ({ids_clause})",
                    conn,
                )
                .set_index('hybas_id')
            )
            pos_df.index = pos_df.index.astype('int64')
        else:
            pos_df = pd.DataFrame(index=basin_set.index)
        pos_df = pos_df.reindex(columns=cont_vars.index)
    else:
        n_nodata_map = {}
        for api_key, row in cont_vars.iterrows():
            zf = _parse_zf(row.get('zero_fraction'))
            is_zero_aware = zf is not None and zf >= zero_fraction_threshold
            if is_zero_aware:
                n_nodata_map[api_key] = 0
            else:
                n = conn.execute(
                    f"SELECT count(*) FROM {table} "
                    f"WHERE {row['db_col']} = -9999 OR {row['db_col']} IS NULL"
                ).fetchone()[0]
                n_nodata_map[api_key] = int(n)

        clean_set    = {k for k, n in n_nodata_map.items() if n == 0}
        affected_set = set(n_nodata_map) - clean_set

        # Monolithic query for clean vars (no nodata in basin table)
        select_parts = ['hybas_id']
        alias_map    = {}
        for api_key, row in cont_vars.iterrows():
            if api_key not in clean_set:
                continue
            alias = f'pos_{api_key}'
            zf    = _parse_zf(row.get('zero_fraction'))
            select_parts.append(
                f"{rank_expr(row['db_col'], row['position_method'], zf, zero_fraction_threshold)} AS {alias}"
            )
            alias_map[alias] = api_key

        clean_sql = (
            f"WITH ranked AS (SELECT {', '.join(select_parts)} FROM {table}) "
            f"SELECT * FROM ranked WHERE hybas_id IN ({ids_clause})"
        )
        pos_clean = (pd.read_sql(clean_sql, conn)
                       .set_index('hybas_id')
                       .rename(columns=alias_map))
        pos_clean.index = pos_clean.index.astype('int64')

        # Two-pass queries for vars with nodata in the basin table
        nodata_frames = []
        for api_key in sorted(affected_set):
            row   = cont_vars.loc[api_key]
            alias = f'pos_{api_key}'
            sql   = two_pass_sql(row['db_col'], alias, row['position_method'],
                                 table, ids_clause)
            df = (pd.read_sql(sql, conn)
                    .set_index('hybas_id')
                    .rename(columns={alias: api_key}))
            df.index = df.index.astype('int64')
            nodata_frames.append(df)

        if nodata_frames:
            pos_nodata = pd.concat(nodata_frames, axis=1)
        else:
            pos_nodata = pd.DataFrame(index=pos_clean.index)

        pos_df = (pd.concat([pos_clean, pos_nodata], axis=1)
                    .reindex(columns=cont_vars.index))

    # ── Step 3: categorical class labels (from view) and IDs (from raw table) ─
    class_label_rows = {}
    class_id_rows    = {}

    for api_key, row in cat_vars.iterrows():
        db_col   = row['db_col']
        id_sql   = (f"SELECT hybas_id, {db_col} AS class_id "
                    f"FROM {table} WHERE hybas_id IN ({ids_clause})")
        id_series = (pd.read_sql(id_sql, conn)
                       .set_index('hybas_id')['class_id'])
        id_series.index = id_series.index.astype('int64')
        class_id_rows[api_key] = id_series

        if api_key in raw_df.columns:
            class_label_rows[api_key] = raw_df[api_key]

    class_label_df = pd.DataFrame(class_label_rows, index=raw_df.index)
    class_id_df    = pd.DataFrame(class_id_rows,    index=raw_df.index)

    # ── Step 4: flags (raw integer from view) ────────────────────────────────
    flag_cols = [k for k in flag_vars.index if k in raw_df.columns]
    flag_df   = raw_df[flag_cols].copy()

    # ── Step 5: assemble output matrix ───────────────────────────────────────
    var_cols  = [c for c in raw_df.columns if c != 'weight']
    matrix_df = (pd.concat([pos_df, class_label_df, flag_df], axis=1)
                   .reindex(columns=var_cols))

    return matrix_df, class_id_df, raw_df


# ── WO4: make_row, projector, assembler, Band T promotion ────────────────────

# Caveat texts live once here; rows carry only keys (Pin 2).
CAVEAT_TEXTS = {
    'lmr_caveat': (
        "Anomaly vs. 850–1850 CE CCSM4 reference frame; "
        "spatial structure reflects reanalysis prior. "
        "At buffer scale the collapsed value is essentially the prior at this location."
    ),
    'hyde_caveat': (
        "HYDE 3.5 cadence-transition artifact: 1950 is the last centennial/decadal "
        "epoch before annual data begins; value may not reflect real land-use change."
    ),
    'hyde_nearest_year': (
        "No HYDE 3.5 epoch falls within this span; nearest available step shown."
    ),
    'geda_caveat': (
        "Great Eurasian Drought Atlas summer (June–August) scPDSI as z-scores: each 0.5° cell relative to its own "
        "1000–2020 record. 1000–1989 is reconstructed from tree rings; 1990–2020 is observed. "
        "Values summarise the distribution of cell scores across the area. "
        "Reliability is lower where and when tree-ring records are sparse."
    ),
    'geda_observed': (
        "Observed, not reconstructed: from 1990 the GEDA values come from CRU TS 4.06 climate data, "
        "not from tree-ring reconstruction."
    ),
    # placeholder wording (reg WO-07), for Karl's review
    'lbda_caveat': (
        "Living Blended Drought Atlas v3, summer (June–August) Palmer Modified Drought Index (PMDI), not standardized, "
        "so its numbers cannot be compared with GEDA's. Before 1900 the values are reconstructed from tree rings; "
        "the reconstructed values of nearby cells can be very similar, so the spread across cells says little about how "
        "the climate varied from place to place. Reconstruction skill is modest and uneven (Cook et al. 2010, Fig. 6), "
        "and the data carry no per-cell measure of it. Coverage is thinner in earlier centuries: the cells with data "
        "grow from 722 in year 0 to the whole contiguous US by 1473."
    ),
    'lbda_instrumental': (
        "Instrumental, not reconstructed: from 1900 the LBDA values come from NOAA's NClimGrid temperature and "
        "precipitation data, not from tree rings, and behave differently from year to year than the reconstruction."
    ),
}

def make_row(
    variable, band, method, unit_type, n_units,
    representative_score, representative_raw, coverage, status,
    # quality flags (Pin 1, 4)
    coherence=None, modality=None, score_suppressed=False,
    weight_at_zero=None,
    caveat=None,          # Pin 2: list of caveat keys; empty list = no caveats
    # temporal fields (B7 only; None on basin-path rows)
    year=None, epoch_year=None,
    units=None,           # native unit label, for display
    detail=None,          # dict: method-specific distribution fields (unit-tagged)
) -> dict:
    """
    Build one complete row dict for any aggregation branch.

    Pin 1: status ∈ ok | outside_active_domain | no_data | not_areal | low_coverage  (never old verdicts)
    Pin 2: caveat is always a list (empty, never null); text lives in CAVEAT_TEXTS
    Pin 4: score_suppressed=True when score is null because two_regime verdict makes
           a single number dishonest; score_suppressed=False + score=None means score
           is not applicable (Band T has no global-percentile ranking)

    Lean-vs-detail is a projection at serialization (project_row), not a branch here.
    make_row always returns the complete object.
    """
    return {
        # identity
        'variable':            variable,
        'band':                band,
        'method':              method,
        'unit_type':           unit_type,
        'n_units':             n_units,
        # headline
        'representative_score': representative_score,
        'representative_raw':   representative_raw,
        'score_suppressed':     score_suppressed,
        # coverage + status
        'coverage':            coverage,
        'status':              status,
        # quality flags
        'coherence':           coherence,
        'modality':            modality,
        'weight_at_zero':      weight_at_zero,
        'caveat':              caveat if caveat is not None else [],
        # temporal (None on non-B7 rows; serializer omits None fields as needed)
        'year':                year,
        'epoch_year':          epoch_year,
        'units':               units,
        # method-specific detail sub-block
        'detail':              detail if detail is not None else {},
    }


def project_row(row, include_detail=False) -> dict:
    """
    Project a complete make_row dict to lean or full form.

    Lean (default, &detail absent): every field except 'detail'.
    Full (&detail): same + the 'detail' sub-block.
    """
    out = {k: v for k, v in row.items() if k != 'detail'}
    if include_detail:
        out['detail'] = row.get('detail', {})
    return out


def assemble_payload(rows, scope, shortfall, bands,
                     temporal=None, include_detail=False, sources=None) -> dict:
    """
    Assemble the top-level Areas payload from a list of make_row dicts.

    Collects all caveat keys referenced by any row and emits the caveat text
    once at top level (Pin 2). Projects each row to lean or full form.

    Parameters
    ----------
    rows         : list of make_row dicts
    scope        : dict — resolved-query echo (type, params, n_units, unit_type)
    shortfall    : float — geographic absence fraction (open water / no basin)
    bands        : list of str — bands requested
    temporal     : dict or None — {from_year, to_year} if Band T was requested
    include_detail : bool — &detail projection flag
    sources      : dict or None — the `sources` block ({used, not_applied}); omitted from the payload when None
    """
    used_keys = set()
    for row in rows:
        used_keys.update(row.get('caveat', []))
    caveats = {k: CAVEAT_TEXTS[k] for k in sorted(used_keys) if k in CAVEAT_TEXTS}

    payload = {
        'scope':        scope,
        'shortfall':    shortfall,
        'bands':        bands,
        'temporal':     temporal,
        'caveats':      caveats,
        'rows':         [project_row(r, include_detail) for r in rows],
    }
    if sources is not None:
        payload['sources'] = sources
    return payload


# ── Band T: promoted from step3b_band_t.ipynb, wired to make_row ─────────────

_HYDE_1950_EPOCH_YEAR = 1950   # cadence-artifact epoch; triggers hyde_caveat


def _agg_hyde_b7(df, var_col, buf_area_m2, histogram=True):
    """Fractional-overlap-weighted sum + per-cell distribution for one HYDE variable.

    HYDE's four land-use variables (cropland/grazing/pasture/rangeland) are stored
    as absolute km² within each cell -- an extensive quantity, not a rate or index.
    representative_raw is therefore the overlap-weighted SUM across contributing
    cells (each cell's value scaled by the fraction of that cell inside the query
    area), the physically correct operator for an extensive quantity. Averaging
    instead (dividing by cell count, as this function did before WO6) understated
    totals by orders of magnitude for any query spanning more than a handful of
    cells -- confirmed against Northern Song ca. 1000 CE, where cropland read
    3.3 km2 pre-fix and ~124,000 km2 after, in line with independent historical
    estimates of Song cultivated area.

    p10/p90/sd/histogram describe the distribution of raw values across the
    contributing cells themselves (weighted by fractional overlap, normalized to
    sum to 1 for quantile purposes) -- a different, complementary quantity from
    the total: "what's typical for one HYDE cell here," not "how much in total."
    Left as a per-cell distribution by this fix; not the same axis as the headline.

    Weight = overlap_m2 / cell_area_m2 (fraction of each cell inside query area).
    Cells that are 10% inside contribute weight 0.1 regardless of their absolute size,
    so unequal cell areas (which vary with latitude) don't bias the per-cell stats.
    Coverage is reported as sum(overlap_m2) / buf_area_m2 (physical coverage).
    w_eff = sum of fractional coverages; honest effective-cell-count for detail block.
    """
    valid = df[df[var_col].notna()].copy()
    if len(valid) == 0:
        return {'representative_raw': None, 'p10': None, 'p90': None,
                'sd': None, 'n_units': 0, 'w_eff': 0.0,
                'coverage': 0.0, 'status': 'no_data', 'histogram': None}
    frac   = (valid['overlap_m2'] / (valid['area_km2'] * 1e6)).values
    w      = frac / frac.sum()
    v      = valid[var_col].values.astype(float)
    total_ = float(np.dot(v, frac))
    mean_  = float(np.dot(v, w))
    return {
        'representative_raw': total_,
        'p10':      weighted_quantile(v, w, 0.1),
        'p90':      weighted_quantile(v, w, 0.9),
        'sd':       float(np.sqrt(np.dot(w, (v - mean_) ** 2))),
        'n_units':  len(valid),
        'w_eff':    round(float(frac.sum()), 2),
        'coverage': float(valid['overlap_m2'].sum()) / buf_area_m2,
        'status':   'ok',
        'histogram': _weighted_histogram(v, frac, unit_type='hyde_cell') if histogram else None,
    }


def _agg_lmr_b7(overlap_m2, values, buf_area_m2):
    """Area-weighted mean for one LMR variable (collapse path; scalar input)."""
    tot_w = float(overlap_m2.sum())
    w     = overlap_m2 / tot_w
    return {
        'representative_raw': float(np.dot(values, w)),
        'coverage':           tot_w / buf_area_m2,
        'status':             'ok',
    }


@dataclass(frozen=True)
class _BandTQuery:
    """What the Band T source blocks share: the query geometry (SQL text), its area, the span and the connection."""
    buf_geom_sql: str
    buf_geog_sql: str
    buf_area_m2: float
    from_year: int
    to_year: int
    resolver_year: object
    conn: object
    permitted: object = None     # set of source ids the request may consult; None = all
    geom: object = None          # (parameterized SQL expression, parameters) for the geometry, for source_registry.check
    hyde_distribution: bool = True   # False: HYDE rows carry no histogram (bins, weights); p10, p90 and the rest stay


class _SourceResult(NamedTuple):
    """One Band T source: its rows, the registry's decision, and an optional note for the `sources` block."""
    rows: list
    decision: object
    note: Optional[str] = None


class _BandTResult(NamedTuple):
    """aggregate_band_t: all rows (HYDE, LMR, eVolv2k order), every decision, and {source id: note}."""
    rows: list
    decisions: list
    notes: dict


def _band_t_query(lat, lon, radius_km, from_year, to_year, conn, geom_wkt, resolver_year, permitted=None, hyde_distribution=True):
    if geom_wkt is not None:
        buf_geom_sql = f"ST_GeomFromText('{geom_wkt}', 4326)"
        buf_geog_sql = f"({buf_geom_sql})::geography"
        geom = ('ST_GeomFromText(%s, 4326)', (geom_wkt,))
    else:
        radius_m     = radius_km * 1000.0
        pt_sql       = f"ST_SetSRID(ST_MakePoint({lon}, {lat}), 4326)"
        buf_geog_sql = f"ST_Buffer({pt_sql}::geography, {radius_m})"
        buf_geom_sql = f"({buf_geog_sql})::geometry"
        geom = ('ST_Buffer(ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography, %s)::geometry', (lon, lat, radius_m))

    buf_area_m2 = float(
        conn.execute(f"SELECT ST_Area({buf_geog_sql})").fetchone()[0]
    )
    return _BandTQuery(buf_geom_sql, buf_geog_sql, buf_area_m2, from_year, to_year, resolver_year, conn, permitted, geom, hyde_distribution)


def _band_t_evolv2k(q):
    """eVolv2k rows: one per event in the span, clipped to the catalog's years."""
    rows = []
    decision = source_registry.check('evolv2k_v4', span=(q.from_year, q.to_year), permitted=q.permitted)

    if decision.applied:
        ev_from, ev_to = decision.span
        events = pd.read_sql(f"""
            SELECT year_ad, vssi_tg
            FROM temporal.evolv2k_v4
            WHERE year_ad BETWEEN {ev_from} AND {ev_to}
            ORDER BY year_ad
        """, q.conn)
        for _, ev in events.iterrows():
            rows.append(make_row(
                variable='evolv2k_vssi', band='T',
                method='global_forcing',
                unit_type='global', n_units=1,
                representative_score=None,
                representative_raw=float(ev['vssi_tg']),
                coverage=None, status='ok',
                year=int(ev['year_ad']), epoch_year=None, units='Tg S',
            ))
    return _SourceResult(rows, decision)


def _band_t_lmr(q):
    """LMR rows: three variables per year in the span, clipped to the data's years."""
    rows = []
    # ── LMR ───────────────────────────────────────────────────────────────────
    # Array slices fetched once per footprint; expanded to annual rows in Python.
    decision = source_registry.check('lmr_v2_1', span=(q.from_year, q.to_year), permitted=q.permitted)

    if decision.applied:
        lmr_from, lmr_to = decision.span
        pg_from, pg_to = lmr_from + 1, lmr_to + 1
        lmr_sql = f"""
        WITH buf AS (SELECT {q.buf_geom_sql} AS buf_geom),
        footprints AS (
            SELECT
                lc.lat,
                CASE WHEN lc.lon > 180 THEN lc.lon - 360 ELSE lc.lon END AS lon_disp,
                lc.pdsi [{pg_from}:{pg_to}]  AS pdsi_slice,
                lc.air  [{pg_from}:{pg_to}]  AS air_slice,
                lc.prate[{pg_from}:{pg_to}]  AS prate_slice,
                ST_MakeEnvelope(
                    CASE WHEN lc.lon > 180 THEN lc.lon - 360 ELSE lc.lon END - 1,
                    lc.lat - 1,
                    CASE WHEN lc.lon > 180 THEN lc.lon - 360 ELSE lc.lon END + 1,
                    lc.lat + 1, 4326) AS fp
            FROM temporal.lmr_climate lc
        )
        SELECT f.pdsi_slice, f.air_slice, f.prate_slice,
               ST_Area(ST_Intersection(f.fp, buf.buf_geom)::geography) AS overlap_m2,
               ST_Area(f.fp::geography)                                 AS cell_area_m2
        FROM footprints f, buf
        WHERE ST_Intersects(f.fp, buf.buf_geom)
        ORDER BY overlap_m2 DESC
        """
        lmr_ts = pd.read_sql(lmr_sql, q.conn)

        ov      = lmr_ts['overlap_m2'].values.astype(float)
        ca      = lmr_ts['cell_area_m2'].values.astype(float)
        frac_l  = ov / ca
        w_lmr   = frac_l / frac_l.sum()
        cov_lmr = float(ov.sum() / q.buf_area_m2)
        n_fp    = len(lmr_ts)
        years_l = list(range(lmr_from, lmr_to + 1))

        pdsi_mat  = np.array(lmr_ts['pdsi_slice'].tolist(),  dtype=float)
        air_mat   = np.array(lmr_ts['air_slice'].tolist(),   dtype=float)
        prate_mat = np.array(lmr_ts['prate_slice'].tolist(), dtype=float) * 86400

        for i, year in enumerate(years_l):
            for api_name, mat, units in [
                ('pdsi',  pdsi_mat,  'dimensionless anomaly'),
                ('air',   air_mat,   'K anomaly'),
                ('prate', prate_mat, 'mm/day anomaly'),
            ]:
                col_vals = mat[:, i]
                hist_l   = _weighted_histogram(col_vals, frac_l, unit_type='lmr_cell')
                if hist_l is not None:
                    hist_l.update({
                        'resolver_year': q.resolver_year,
                        'band_t_from':   q.from_year,
                        'band_t_to':     q.to_year,
                    })
                rows.append(make_row(
                    variable=f'lmr_{api_name}', band='T',
                    method='grid_areal_distribution',
                    unit_type='lmr_cell', n_units=n_fp,
                    representative_score=None,
                    representative_raw=float(np.dot(col_vals, w_lmr)),
                    coverage=cov_lmr, status='ok',
                    caveat=['lmr_caveat'],
                    year=year, epoch_year=None, units=units,
                    detail={'distribution': hist_l},
                ))
    return _SourceResult(rows, decision)


def _band_t_hyde(q):
    """HYDE rows: four land-use variables per epoch in the span (the nearest epoch when none fall in it)."""
    rows = []
    decision = source_registry.check('hyde_3_5', span=(q.from_year, q.to_year), permitted=q.permitted)
    if not decision.applied:
        return _SourceResult(rows, decision)
    # ── HYDE ──────────────────────────────────────────────────────────────────
    # One row per cell: the overlap with the geometry is computed once (MATERIALIZED), and each variable's array is
    # sliced to the span's steps and reduced per step in numpy, as for LMR and GEDA. (A row per cell and step made the
    # cost grow with cells x steps, and with the outline of the geometry: minutes for a modern state.)
    # Nearest-year fallback: if no HYDE step falls within the span (common for narrow polity slices between centennial
    # epochs), use the closest epoch so that some HYDE context always appears in the signature.
    times = q.conn.execute("SELECT step_idx, year_ce FROM temporal.hyde_times ORDER BY step_idx").fetchall()
    steps = [(i, y) for i, y in times if q.from_year <= y <= q.to_year]
    is_nearest = not steps
    if is_nearest:
        mid = (q.from_year + q.to_year) // 2
        steps = [min(times, key=lambda t: abs(t[1] - mid))]
    lo, hi = steps[0][0] + 1, steps[-1][0] + 1       # steps are contiguous in step_idx; Postgres arrays count from 1
    n_steps = hi - lo + 1
    hyde_vars = ('cropland', 'grazing', 'pasture', 'rangeland')
    hyde_sql = f"""
    WITH buf AS (SELECT {q.buf_geom_sql} AS buf_geom),
    cell_overlaps AS MATERIALIZED (
        SELECT hc.area_km2,
               ST_Area(ST_Intersection(hc.geom, buf.buf_geom)::geography) AS overlap_m2,
               hc.cropland [{lo}:{hi}] AS cropland, hc.grazing [{lo}:{hi}] AS grazing,
               hc.pasture [{lo}:{hi}] AS pasture, hc.rangeland [{lo}:{hi}] AS rangeland
        FROM temporal.hyde_cells hc, buf
        WHERE ST_Intersects(hc.geom, buf.buf_geom)
    )
    SELECT area_km2, overlap_m2, cropland, grazing, pasture, rangeland
    FROM cell_overlaps
    WHERE overlap_m2 > 0
    """
    area_parts, ovl_parts, val_parts = [], [], {v: [] for v in hyde_vars}
    limit_s  = BAND_T_TIME_LIMIT_S
    deadline = time.monotonic() + limit_s
    q.conn.execute("SELECT set_config('statement_timeout', %s, false)", (str(int(limit_s * 1000)),))
    try:
        with q.conn.cursor() as cur:                   # fetched in chunks: a large polity is tens of thousands of cells x steps
            cur.execute(hyde_sql)
            while True:
                chunk = cur.fetchmany(5000)
                if not chunk:
                    break
                if time.monotonic() > deadline:
                    raise BandTTimeLimit(limit_s)
                area_c, ovl_c, *arrs = zip(*chunk)
                area_parts.append(np.array(area_c, dtype=float))
                ovl_parts.append(np.array(ovl_c, dtype=float))
                for var, arr in zip(hyde_vars, arrs):
                    val_parts[var].append(np.array([a if a is not None else [None] * n_steps for a in arr], dtype=float))
    except pg_errors.QueryCanceled:
        raise BandTTimeLimit(limit_s) from None
    q.conn.execute("SELECT set_config('statement_timeout', '0', false)")
    if not area_parts:
        return _SourceResult(rows, decision)
    base = pd.DataFrame({'area_km2': np.concatenate(area_parts), 'overlap_m2': np.concatenate(ovl_parts)})
    values = {v: np.vstack(val_parts[v]) for v in hyde_vars}

    for k, (_, year_ce) in enumerate(steps):
        if time.monotonic() > deadline:
            raise BandTTimeLimit(limit_s)
        yr     = int(year_ce)
        caveat = ['hyde_caveat'] if yr == _HYDE_1950_EPOCH_YEAR else []
        if is_nearest:
            caveat.append('hyde_nearest_year')
        for var, units in [('cropland', 'km²'), ('grazing', 'km²'),
                           ('pasture',  'km²'), ('rangeland', 'km²')]:
            agg = _agg_hyde_b7(base.assign(**{var: values[var][:, k]}), var, q.buf_area_m2, histogram=q.hyde_distribution)
            hist_h = agg['histogram']
            if hist_h is not None:
                hist_h.update({
                    'resolver_year': q.resolver_year,
                    'band_t_from':   q.from_year,
                    'band_t_to':     q.to_year,
                })
            rows.append(make_row(
                variable=f'hyde_{var}', band='T',
                method='grid_areal_distribution',
                unit_type='hyde_cell', n_units=agg['n_units'],
                representative_score=None,
                representative_raw=agg['representative_raw'],
                coverage=agg['coverage'], status=agg['status'],
                caveat=caveat,
                year=yr, epoch_year=yr, units=units,
                detail={
                    'p10':          agg['p10'],
                    'p90':          agg['p90'],
                    'sd':           agg['sd'],
                    'w_eff':        agg['w_eff'],
                    'unit':         'km2_per_cell',
                    'distribution': hist_h,
                },
            ))
    nearest = sorted({r['year'] for r in rows if 'hyde_nearest_year' in r.get('caveat', [])})
    return _SourceResult(rows, decision, f'nearest step: {nearest[0]}' if nearest else None)


def _band_t_geda(q):
    """GEDA rows: one summer scPDSI row per year in the span (1000-2020), shaped like the LMR rows.

    The registry decides whether the source applies (years, cells under the geometry, coverage rule). Zero cells
    is a normal outcome, not an error: no rows, and the decision says why."""
    rows = []
    decision = source_registry.check('geda', span=(q.from_year, q.to_year), geometry=q.geom,
                                     permitted=q.permitted, conn=q.conn)
    if not decision.applied:
        return _SourceResult(rows, decision)

    g_from, g_to = decision.span
    first_year = source_registry.years_covered('geda')[0]
    units = source_registry.entry('geda')['selects']['variables'][0]['units']
    geom_sql, geom_params = q.geom
    cells = q.conn.execute(sql.SQL("""
        WITH g AS (SELECT {geom} AS geom)
        SELECT c.scpdsi[(%s)::int:(%s)::int],
               ST_Area(ST_Intersection(c.cell_geom, g.geom)::geography) AS overlap_m2,
               c.area_km2 * 1e6 AS cell_m2
        FROM temporal.geda_climate c, g
        WHERE ST_Intersects(c.cell_geom, g.geom)
        ORDER BY overlap_m2 DESC""").format(geom=sql.SQL(geom_sql)),
        (*geom_params, g_from - first_year + 1, g_to - first_year + 1)).fetchall()

    overlap = np.array([c[1] for c in cells], dtype=float)
    keep    = overlap > 0                                     # cells that only touch the geometry carry no weight
    matrix  = np.array([c[0] for c, k in zip(cells, keep) if k], dtype=float)      # cells x years
    frac    = overlap[keep] / np.array([c[2] for c in cells], dtype=float)[keep]   # share of each cell inside the geometry
    weight  = frac / frac.sum()
    status  = 'low_coverage' if decision.flag == 'low_coverage' else 'ok'

    for i, year in enumerate(range(g_from, g_to + 1)):
        col  = matrix[:, i]
        hist = _weighted_histogram(col, frac, unit_type='geda_cell')
        if hist is not None:
            hist.update({
                'resolver_year': q.resolver_year,
                'band_t_from':   q.from_year,
                'band_t_to':     q.to_year,
            })
        rows.append(make_row(
            variable='geda_scpdsi', band='T',
            method='grid_areal_distribution',
            unit_type='geda_cell', n_units=len(col),
            representative_score=None,
            representative_raw=float(np.dot(col, weight)),
            coverage=decision.coverage, status=status,
            caveat=['geda_caveat'] + source_registry.year_caveats('geda', year),
            year=year, epoch_year=None, units=units,
            detail={'distribution': hist, 'w_eff': round(float(frac.sum()), 2)},
        ))
    note = f'covers {decision.coverage:.1%} of the area' if decision.flag == 'low_coverage' else None
    return _SourceResult(rows, decision, note)


# A year's coverage is "clearly below" the later years' when it is more than this many points under the span's final year: one cell
# entering can add only a point or two of the area, which is not worth a note, and five points is a difference a reader sees.
LBDA_CLEARLY_BELOW = 0.05


def _pct(lo, hi):
    a, b = f'{lo:.0%}', f'{hi:.0%}'
    return a if a == b else f'{a[:-1]}-{b}'


def _lbda_coverage_note(rows):
    """The `sources` note for LBDA: the early years whose coverage is clearly below the later years' ("early years cover less of
    the area: 150-209 at 77-95%, against 100% from 210 on"), else, when coverage is low throughout, how much of the area it covers.
    None when coverage is the same (within LBDA_CLEARLY_BELOW) all along and not low."""
    if not rows:
        return None
    final = rows[-1]['coverage']                      # coverage never falls with the year, so the final year is the highest
    thin = [r for r in rows if r['coverage'] < final - LBDA_CLEARLY_BELOW]
    if thin:
        a, b = thin[0]['year'], thin[-1]['year']
        return (f"early years cover less of the area: {a}-{b} at {_pct(min(r['coverage'] for r in thin), max(r['coverage'] for r in thin))}, "
                f"against {final:.0%} from {b + 1} on")
    low = [r for r in rows if r['status'] == 'low_coverage']
    if low:
        return f"covers {_pct(min(r['coverage'] for r in low), max(r['coverage'] for r in low))} of the area"
    return None


def _band_t_lbda(q):
    """LBDA rows: one summer PMDI row per year in the span (0-2025), shaped like the GEDA rows.

    Coverage is judged year by year (the cells with data grow through time): the registry clips the span to the years in
    which the cells that have a value cover enough of the area, and gives each year's coverage. A year's histogram and mean
    use only the cells that have a value that year."""
    rows = []
    decision = source_registry.check('lbda_v3', span=(q.from_year, q.to_year), geometry=q.geom,
                                     permitted=q.permitted, conn=q.conn)
    if not decision.applied:
        return _SourceResult(rows, decision)

    g_from, g_to = decision.span
    first_year = source_registry.years_covered('lbda_v3')[0]
    units = source_registry.entry('lbda_v3')['selects']['variables'][0]['units']
    ok_from = source_registry.entry('lbda_v3')['selects']['coverage_rule']['ok_from']
    geom_sql, geom_params = q.geom
    cells = q.conn.execute(sql.SQL("""
        WITH g AS (SELECT {geom} AS geom)
        SELECT c.pmdi[(%s)::int:(%s)::int],
               ST_Area(ST_Intersection(c.cell_geom, g.geom)::geography) AS overlap_m2,
               c.area_km2 * 1e6 AS cell_m2
        FROM temporal.lbda_climate c, g
        WHERE ST_Intersects(c.cell_geom, g.geom)
        ORDER BY overlap_m2 DESC""").format(geom=sql.SQL(geom_sql)),
        (*geom_params, g_from - first_year + 1, g_to - first_year + 1)).fetchall()

    overlap = np.array([c[1] for c in cells], dtype=float)
    keep    = overlap > 0                                     # cells that only touch the geometry carry no weight
    matrix  = np.array([c[0] for c, k in zip(cells, keep) if k], dtype=float)      # cells x years; NaN before a cell's first year
    frac    = overlap[keep] / np.array([c[2] for c in cells], dtype=float)[keep]   # share of each cell inside the geometry

    for i, year in enumerate(range(g_from, g_to + 1)):
        has  = np.isfinite(matrix[:, i])                      # only the cells that have a value this year
        col, fr = matrix[has, i], frac[has]
        cov  = decision.coverage_by_year[year]
        hist = _weighted_histogram(col, fr, unit_type='lbda_cell')
        if hist is not None:
            hist.update({
                'resolver_year': q.resolver_year,
                'band_t_from':   q.from_year,
                'band_t_to':     q.to_year,
            })
        rows.append(make_row(
            variable='lbda_pmdi', band='T',
            method='grid_areal_distribution',
            unit_type='lbda_cell', n_units=len(col),
            representative_score=None,
            representative_raw=float(np.dot(col, fr / fr.sum())),
            coverage=cov, status='low_coverage' if cov < ok_from else 'ok',
            caveat=['lbda_caveat'] + source_registry.year_caveats('lbda_v3', year),
            year=year, epoch_year=None, units=units,
            detail={'distribution': hist, 'w_eff': round(float(fr.sum()), 2)},
        ))
    return _SourceResult(rows, decision, _lbda_coverage_note(rows))


def aggregate_band_t(lat, lon, radius_km, from_year, to_year, conn,
                     geom_wkt=None, resolver_year=None, permitted=None, hyde_distribution=True):
    """
    Band T aggregator: HYDE (grid_areal_distribution) + LMR (grid_areal_collapsed) +
    eVolv2k (global_forcing) for a query area over a year span.

    Promoted from step3b_band_t.ipynb Cell 13; wired to make_row instead of _row.

    Changes vs. notebook aggregate_band_t:
    - lmr_caveat applied to every LMR row (missing from notebook's aggregate path)
    - hyde_caveat applied to HYDE rows where epoch_year == 1950
    - status uses Pin 1 vocabulary (no_data instead of no_events when eVolv2k absent)
    - coverage_weight renamed to coverage; p10/p90/sd moved to detail sub-block
    - WO15: HYDE and LMR weights changed from overlap_m2/sum(overlap_m2) to
      overlap_m2/cell_area_m2 (fractional coverage of each cell's own area), so cells
      at different latitudes are not biased by their absolute size. HYDE detail block
      gains w_eff (sum of fractional coverages; honest effective cell count).

    Parameters
    ----------
    lat, lon    : float — WGS-84 coordinates (buffer centre, or point within polygon)
    radius_km   : float — buffer radius in km; ignored when geom_wkt is provided
    from_year   : int   — start of span (CE)
    to_year     : int   — end of span (CE)
    conn        : psycopg3 connection
    geom_wkt    : str or None — WKT polygon to use instead of a circular buffer;
                  when provided, lat/lon/radius_km are not used for geometry
    permitted   : set of source ids to consult (e.g. {'hyde_3_5', 'evolv2k_v4'}); None = all
    hyde_distribution : bool — False leaves the histogram (bins, weights) out of HYDE rows; the other numbers are unchanged

    Returns
    -------
    _BandTResult(rows, decisions, notes): rows are make_row dicts to pass to assemble_payload;
    decisions are the registry's check() results; notes is {source id: text} for the `sources` block
    """
    q = _band_t_query(lat, lon, radius_km, from_year, to_year, conn, geom_wkt, resolver_year, permitted, hyde_distribution)

    results = [_band_t_hyde(q), _band_t_lmr(q), _band_t_evolv2k(q), _band_t_geda(q), _band_t_lbda(q)]
    return _BandTResult(
        rows=[r for res in results for r in res.rows],
        decisions=[res.decision for res in results],
        notes={res.decision.source_id: res.note for res in results if res.note},
    )


_BLOCK1_CLUSTERS = frozenset({'continental-gradient', 'scale-dependent', 'local-anomaly'})

# river_area (local-anomaly) moves to B1 (WO_dominant-basin-scope-fix) -- it's a local,
# non-cumulative spatial-extent measure, no reason it needed winner-take-all selection.
# river_area_upstream shares the same typology_cluster and IS present in the persist view
# (attach_values builds a score column for every continuous catalog variable regardless of
# dispatch block), so it would silently ride along into B1 too without this exclusion --
# stays deferred/out of scope, unchanged from its prior B5 status (register).
_B1_EXCLUDE = frozenset({'river_area_upstream'})


# ── WO3: dispatch ─────────────────────────────────────────────────────────────


def dispatch_variable(typology_cluster, kind):
    """
    Route a variable to its primary aggregation block.

    Parameters
    ----------
    typology_cluster : str or None/NaN — from meta_df['typology_cluster']
    kind             : str             — 'continuous', 'categorical', or 'flag'

    Returns
    -------
    str: one of 'B1', 'B2', 'B3', 'B4', 'B5', or 'unknown'

    Routing rules (typology_cluster is the governing axis; kind breaks ties
    for NaN-cluster variables):

        categorical  (any cluster)                        → B3  class_mixture
        flag         (any cluster)                        → B4  flag / structural
        continuous + {continental-gradient, scale-dependent, local-anomaly} → B1  area_weighted
        continuous + network-topology                     → B2  dominant_basin
        continuous + NaN cluster                          → B5  distribution_only

    Dropped from WO3 proposed signature:
        zero_fraction — confirmed NOT a routing input; only affects scoring within
        B1 (zero-aware PARTITION variant vs standard PERCENT_RANK). Twelve zero-
        inflated B1 vars all route to area_weighted, confirming the drop.

    Block-internal exclusions NOT handled here (by design — locked principle):
        strata_code          dispatched → B3 but excluded within B3 (opaque codes)
        ecoregion            dispatched → B3 but deduped within B3 (same col as eco_id)
        river_area_upstream  dispatched → B1 but excluded within B1 (_B1_EXCLUDE) --
                             stays deferred/out of scope (register); present in the persist
                             view but never aggregated
        endorheic/coast_flag dispatched → B4 but produce synthetic outputs (outlet_type
                             via class_mixture, coast_fraction via flag_fraction);
                             neither appears standalone in step3_results.tsv

    Band T (HYDE / LMR / eVolv2k) is a separate notebook path (step3b); none of those
    variables appear in step2_meta.tsv, so dispatch_variable never sees them.

    B6 (modality) is not a dispatch target — it is a post-B1/B5 refinement.
    """
    if kind == 'categorical':
        return 'B3'
    if kind == 'flag':
        return 'B4'
    # kind == 'continuous' from here
    tc = typology_cluster
    if pd.isna(tc) if isinstance(tc, float) else tc is None:
        return 'B5'
    if tc in _BLOCK1_CLUSTERS:
        return 'B1'
    if tc == 'network-topology':
        return 'B2'
    return 'unknown'


# ── WO5: B2 dominant_basin ────────────────────────────────────────────────────

# WO_dominant-basin-scope-fix (2026-09-06): discharge is well-posed for a compact,
# point-anchored buffer (WO5's own validated case -- Timbuktu/Niger) and for a single basin
# (n=1, no selection at all), but not for a large, irregular multi-basin polygon/polity --
# even a correctly-overlap-gated carrier basin only answers "how big is the biggest river
# touching this boundary," a boundary-membership fact, not a region-characterizing statistic
# comparable to an area-weighted climate mean. `areal_signature_polygon` tags both bare
# polygons and named polities as scope['type']=='polity' -- one value to gate on.
_B2_NOT_AREAL_SCOPES = frozenset({'polity'})


def _mark_b2_not_areal(rows):
    """
    Suppress B2's headline for polygon/polity scope -- rows stay present (not silently
    dropped) with status='not_areal' and no numeric value that could be misread as an
    area-representative percentile or raw discharge. detail['dominant_hybas_id'] is kept
    for traceability. See _B2_NOT_AREAL_SCOPES for why.
    """
    for row in rows:
        row['status']                = 'not_areal'
        row['representative_score']  = None
        row['representative_raw']    = None
    return rows


def aggregate_b2(basin_set, matrix_df, raw_df, meta_df) -> list:
    """
    Block 2: network-topology dominant-basin aggregation.

    Discharge is cumulative — each basin already integrates upstream flow.
    Dominant river = basin with highest annual discharge (discharge_yr) in the
    buffer set. All three network-topology variables read from that one basin.

    n_units is the full buffer-set size (not 1): the dominant basin was *selected
    from* the full set; see WO5 report for the contract-tension note.

    discharge_min > 0 → perennial stored as detail['perennial'] on the
    discharge_min row (engine enrichment; not present in the frozen step3 TSV).

    Parameters
    ----------
    basin_set  : DataFrame — hybas_id as index (or column), weight column
    matrix_df  : DataFrame — hybas_id as index; continuous position scores
    raw_df     : DataFrame — hybas_id as index; weight + raw values from view
    meta_df    : DataFrame — api_key as index; columns include band,
                             typology_cluster, kind

    Returns
    -------
    list of make_row dicts — one per network-topology variable
    """
    if 'hybas_id' in basin_set.columns:
        basin_set = basin_set.set_index('hybas_id')
    basin_set.index = basin_set.index.astype('int64')

    nt_vars     = meta_df[meta_df['typology_cluster'] == 'network-topology']
    dominant_id = int(raw_df['discharge_yr'].idxmax())
    n_total     = len(raw_df)

    rows = []
    for api_key, vrow in nt_vars.iterrows():
        score   = round(float(matrix_df.loc[dominant_id, api_key]), 2)
        raw_val = round(float(raw_df.loc[dominant_id, api_key]),    3)
        band    = str(vrow.get('band', 'B'))

        detail = {'dominant_hybas_id': dominant_id}
        if api_key == 'discharge_min':
            detail['perennial'] = bool(raw_val > 0)

        rows.append(make_row(
            variable=api_key, band=band,
            method='dominant_basin',
            unit_type='basin', n_units=n_total,
            representative_score=score,
            representative_raw=raw_val,
            coverage=1.0, status='ok',
            units='m³/s',
            detail=detail,
        ))

    return rows


# ── WO7: B3 class_mixture ─────────────────────────────────────────────────────

# Categoricals excluded from B3: strata_code (opaque codes, see register) and
# ecoregion (deduped into eco_id — same db_col; eco_id row wins).
_B3_EXCLUDE = frozenset({'strata_code', 'ecoregion'})

# eco_id's integer column and text label column have different names in the view.
# matrix_df['eco_id'] contains integers (the view's eco_id col);
# matrix_df['ecoregion'] contains the human-readable text.
# For all other categoricals label col == api_key.
_B3_LABEL_COL = {'eco_id': 'ecoregion'}


def aggregate_b3(basin_set, matrix_df, class_id_df, meta_df,
                 plurality_threshold=0.85,
                 min_share_epsilon=1e-6,
                 low_coverage_floor=0.50) -> list:
    """
    Block 3: categorical class-mixture aggregation.

    For each categorical variable (9 vars, excluding strata_code and ecoregion):
      - class IDs come from class_id_df (integers from raw table via db_col)
      - text labels come from matrix_df (view text column; eco_id uses 'ecoregion' col)
      - NoData = class_id with no known text label; those basins drop out
      - surviving weights renormalized within the valid set → proportions per class
      - coherence: 'concentrated' if modal_share >= plurality_threshold, else 'mixed'
      - detail carries modal summary + full per-class mixture with labels

    representative_raw is always None — modal label lives in detail, not the lean row.
    n_units = valid-data basin count for that variable (not necessarily the full set).
    coverage = sum of weights over valid-data basins (unnormalized buffer fraction).

    Parameters
    ----------
    basin_set    : DataFrame — hybas_id as index (or column), weight column
    matrix_df    : DataFrame — hybas_id as index; categorical text labels (and eco_id ints)
    class_id_df  : DataFrame — hybas_id as index; integer class IDs per categorical var
    meta_df      : DataFrame — api_key as index; columns include band, kind

    Returns
    -------
    list of make_row dicts — one per B3 variable, in meta_df order
    """
    if 'hybas_id' in basin_set.columns:
        basin_set = basin_set.set_index('hybas_id')
    basin_set.index = basin_set.index.astype('int64')
    class_id_df = class_id_df.copy()
    class_id_df.index = class_id_df.index.astype('int64')
    matrix_df = matrix_df.copy()
    matrix_df.index = matrix_df.index.astype('int64')

    b3_meta = meta_df[
        (meta_df['kind'] == 'categorical') &
        (~meta_df.index.isin(_B3_EXCLUDE))
    ]
    b3_vars = [v for v in b3_meta.index if v in class_id_df.columns]

    # Build label_map: api_key → {class_id(int): label(str)}
    label_map = {}
    for var in b3_vars:
        label_col = _B3_LABEL_COL.get(var, var)
        if label_col not in matrix_df.columns:
            label_map[var] = {}
            continue
        ids    = class_id_df[var]
        labels = matrix_df[label_col]
        pairs  = pd.concat([ids, labels], axis=1)
        pairs.columns = ['class_id', 'label']
        valid = pairs.dropna(subset=['label'])
        valid = valid[valid['label'].apply(lambda x: isinstance(x, str))]
        label_map[var] = {int(r['class_id']): r['label']
                          for _, r in valid.iterrows()}

    joined = basin_set[['weight']].join(class_id_df[b3_vars], how='inner')

    rows = []
    for var in b3_vars:
        band = str(b3_meta.loc[var, 'band'])
        col  = joined[var]
        w    = joined['weight']

        valid_ids  = set(label_map.get(var, {}).keys())
        mask       = col.isin(valid_ids)
        surviving_w = w[mask]
        cov_weight  = float(surviving_w.sum())
        n_basins    = int(mask.sum())

        if cov_weight < 1e-9:
            rows.append(make_row(
                variable=var, band=band,
                method='class_mixture', unit_type='basin', n_units=0,
                representative_score=None, representative_raw=None,
                coverage=0.0, status='no_data', coherence=None,
                detail={'modal_class_id': None, 'modal_label': None,
                        'modal_share': None, 'n_classes': 0,
                        'concentration': None, 'mixture': []},
            ))
            continue

        status_val = 'low_coverage' if cov_weight < low_coverage_floor else 'ok'

        w_norm = surviving_w / cov_weight
        ids    = col[mask].astype(int)

        props = (pd.DataFrame({'class_id': ids.values, 'w': w_norm.values})
                 .groupby('class_id')['w'].sum()
                 .reset_index()
                 .rename(columns={'w': 'proportion'}))
        props = props[props['proportion'] >= min_share_epsilon].copy()
        props['label'] = props['class_id'].map(label_map[var])
        props = props.sort_values('proportion', ascending=False).reset_index(drop=True)

        modal       = props.iloc[0]
        n_classes   = len(props)
        hhi         = float((props['proportion'] ** 2).sum())
        modal_share = round(float(modal['proportion']), 4)
        coherence   = 'concentrated' if modal_share >= plurality_threshold else 'mixed'

        modal_label = str(modal['label'])

        mixture = [
            {'class_id':    int(r['class_id']),
             'class_label': str(r['label']),
             'weight':      round(float(r['proportion']), 6)}
            for _, r in props.iterrows()
        ]

        rows.append(make_row(
            variable=var, band=band,
            method='class_mixture', unit_type='basin', n_units=n_basins,
            representative_score=None,
            representative_raw=modal_label,
            coverage=round(cov_weight, 4),
            status=status_val, coherence=coherence,
            detail={
                'modal_class_id': int(modal['class_id']),
                'modal_share':    modal_share,
                'n_classes':      n_classes,
                'concentration':  round(hhi, 4),
                'mixture':        mixture,
            },
        ))

    return rows


# ── WO8: B4 flag / structural ─────────────────────────────────────────────────

_OUTLET_TYPE_LABELS = {
     0: 'Exorheic, non-coastal',
     1: 'Exorheic, coastal',
    10: 'Endorheic (drains to inland sink)',
    20: 'Terminal sink basin',
}


def aggregate_b4(basin_set, raw_df,
                 plurality_threshold=0.85,
                 min_share_epsilon=1e-6) -> list:
    """
    Block 4: flag/structural aggregation.

    Synthesizes two outputs from the raw endorheic (0/1/2) and coast_flag (0/1)
    fields; neither input is emitted as a standalone row.

    outlet_type  — method='class_mixture'; per-basin class = endo*10 + coast:
                   0=Exorheic non-coastal, 1=Exorheic coastal,
                   10=Endorheic (inland sink), 20=Terminal sink.
                   Exclusivity invariant asserted: coast=1 never co-occurs with endo>0.
                   representative_raw = modal class label (WO7b convention).
                   coherence: concentrated|mixed by plurality_threshold.

    coast_fraction — method='flag_fraction'; area-weighted fraction of basins with
                     coast_flag=1. representative_raw = the fraction (0.0–1.0).
                     coherence=None (scalar; no concentrated/mixed concept applies).

    Parameters
    ----------
    basin_set  : DataFrame — hybas_id as index (or column), weight column
    raw_df     : DataFrame — hybas_id as index; must contain endorheic, coast_flag,
                             and weight columns

    Returns
    -------
    list of two make_row dicts: [outlet_type_row, coast_fraction_row]
    """
    if 'hybas_id' in basin_set.columns:
        basin_set = basin_set.set_index('hybas_id')
    basin_set.index = basin_set.index.astype('int64')
    raw_df = raw_df.copy()
    raw_df.index = raw_df.index.astype('int64')

    w     = basin_set['weight']
    endo  = raw_df.loc[w.index, 'endorheic'].astype(int)
    coast = raw_df.loc[w.index, 'coast_flag'].astype(int)

    bad = ((coast == 1) & (endo >= 1)).sum()
    assert bad == 0, f'Exclusivity violated: {bad} basin(s) with coast=1 & endo>=1'

    ot_id = endo * 10 + coast

    # ── outlet_type class_mixture ──
    props = (pd.DataFrame({'class_id': ot_id.values, 'w': w.values})
             .groupby('class_id')['w'].sum()
             .reset_index()
             .rename(columns={'w': 'proportion'}))
    props = props[props['proportion'] >= min_share_epsilon].copy()
    props['label'] = props['class_id'].map(_OUTLET_TYPE_LABELS)
    props = props.sort_values('proportion', ascending=False).reset_index(drop=True)

    modal       = props.iloc[0]
    modal_share = round(float(modal['proportion']), 4)
    n_classes   = len(props)
    hhi         = round(float((props['proportion'] ** 2).sum()), 4)
    coherence   = 'concentrated' if modal_share >= plurality_threshold else 'mixed'
    cov_weight  = round(float(w.sum()), 4)

    mixture = [
        {'class_id':    int(r['class_id']),
         'class_label': str(r['label']),
         'weight':      round(float(r['proportion']), 6)}
        for _, r in props.iterrows()
    ]

    ot_row = make_row(
        variable='outlet_type', band='E',
        method='class_mixture', unit_type='basin', n_units=len(w),
        representative_score=None,
        representative_raw=str(modal['label']),
        coverage=cov_weight, status='ok', coherence=coherence,
        detail={
            'modal_class_id': int(modal['class_id']),
            'modal_share':    modal_share,
            'n_classes':      n_classes,
            'concentration':  hhi,
            'mixture':        mixture,
        },
    )

    # ── coast_fraction flag_fraction ──
    coast_frac = round(float((coast * w).sum()), 6)

    cf_row = make_row(
        variable='coast_fraction', band='E',
        method='flag_fraction', unit_type='basin', n_units=len(w),
        representative_score=None,
        representative_raw=coast_frac,
        coverage=cov_weight, status='ok', coherence=None,
    )

    return [ot_row, cf_row]


# ── WO9: B5 fallback + extreme ────────────────────────────────────────────────

# river_area moved to B1 (WO_dominant-basin-scope-fix, area-weighted -- see _BLOCK1_CLUSTERS);
# the extreme path is now empty but left in place -- structurally sound if a future variable
# ever needs a genuine carrier-basin treatment for something other than river_area.
_B5_EXTREME_VARS    = frozenset()
_SPREAD_THRESHOLD   = 20.0  # legacy IQR-based cutoff -- no longer drives coherence (see
                            # classify_dispersion below, WO_dispersion-tag-revision); iqr/p25/p75
                            # are still computed and emitted in detail as secondary diagnostics.


# ── WO_dispersion-tag-revision: core share + split ─────────────────────────────
# Replaces weighted IQR as the B1/B5 coherence driver. WO06 found IQR reports a
# degenerate 0.00 on zero-inflated distributions (a tie spanning >=50% of the
# weight pulls both p25 and p75 inside it), asserting uniformity a real minority
# contradicts, and confirmed core share tracks visual reading where IQR does not.

_CORE_SHARE_DELTA     = 15    # half-width; WO06 stability finding (Spearman rho 0.92-0.93
                              # between adjacent deltas -- delta is a legibility choice)
_CORE_SHARE_CUTOFF    = 0.65  # concentrated if core_share >= T, else spread -- provisional,
                              # not derived by this WO (the null floor itself moves with region
                              # size, ~0.34-0.46 across the Lovejoy set); hand-set for legibility,
                              # Karl to retune after visual review
_SPLIT_TIE_MIN_WEIGHT = 0.50  # split candidate: a single tied score holds >= half the weight --
                              # exactly the point IQR degenerates to 0.00 (both p25 and p75 land
                              # inside a tie this size), not an arbitrary round number
_SPLIT_MIN_RESIDUAL   = 0.10  # ...and a real, separate population sits outside the core window
                              # (a big tie alone is not split -- e.g. Western Sahara/precip_yr,
                              # WO06's control panel: near-total spike, no meaningful residual)
_MIN_COHERENT_BASINS  = 5     # below this, core_share is empirically pinned near 1.0 regardless
                              # of the underlying values -- confirmed live (WO_region-distinct-
                              # iveness-readout, 2026-09-06): Canarias, n=2, shows core_share
                              # 0.9999-1.0 and 'concentrated' on all 22 scored variables. Same
                              # WO06 floor already used to exclude low-n regions from the
                              # core-share validation itself; n_units==1 is a stricter,
                              # mathematically exact case of the same problem, handled separately
                              # by _backfill_single_basin_raw (see _suppress_low_n_coherence).


def core_share_window(scores, wts_norm, delta=_CORE_SHARE_DELTA, step=1):
    """
    Max weighted share inside any window of width 2*delta on the global percentile
    axis [0, 100], slid at `step`-rank increments. No mode estimation, no
    tie-breaking -- exhaustive scan.

    scores, wts_norm : np.array — notna-filtered; weights_norm sums to 1

    Returns (share, window_lo, window_hi).
    """
    positions = np.arange(0, 100 - 2 * delta + step, step)
    best_share, best_lo = 0.0, 0.0
    for lo in positions:
        hi = lo + 2 * delta
        share = float(wts_norm[(scores >= lo) & (scores <= hi)].sum())
        if share > best_share:
            best_share, best_lo = share, lo
    return best_share, float(best_lo), float(best_lo + 2 * delta)


def _largest_tie_weight(scores, wts_norm):
    """Weight held by the single most common score value -- the zero-inflation signal
    a density-gap heuristic can't reliably see (validated against WO06's disagreement
    set: a real gap-shaped shoulder, e.g. pct_sand_upstream, has no dominant tie and
    is correctly not split; the archetypal zero-inflated cases sit at 77-82% tie
    weight vs. 9-33% for the shoulder/bimodal-but-untied counter-examples)."""
    order = np.argsort(scores)
    s_sorted, w_sorted = scores[order], wts_norm[order]
    best = 0.0
    i, n = 0, len(s_sorted)
    while i < n:
        j = i
        while j < n and s_sorted[j] == s_sorted[i]:
            j += 1
        best = max(best, float(w_sorted[i:j].sum()))
        i = j
    return best


def classify_dispersion(scores, wts_norm,
                        delta=_CORE_SHARE_DELTA,
                        cutoff=_CORE_SHARE_CUTOFF,
                        tie_min_weight=_SPLIT_TIE_MIN_WEIGHT,
                        min_residual=_SPLIT_MIN_RESIDUAL):
    """
    Dispersion tag: 'concentrated' | 'spread' | 'split'. Checked in that order --
    split is layered on top of (not decided against) the concentrated/spread split,
    since a split case can also read as high-core-share (e.g. karst_upstream at
    core_share=0.79 would otherwise pass a 0.65 cutoff as 'concentrated').

    Returns (tag, core_share, window_lo, window_hi).
    """
    share, lo, hi = core_share_window(scores, wts_norm, delta)
    tie_weight = _largest_tie_weight(scores, wts_norm)
    if tie_weight >= tie_min_weight and (1.0 - share) >= min_residual:
        tag = 'split'
    elif share >= cutoff:
        tag = 'concentrated'
    else:
        tag = 'spread'
    return tag, share, lo, hi


def aggregate_b5(basin_set, matrix_df, raw_df, meta_df):
    """
    Block 5: fallback aggregation — two sub-paths.

    distribution_only — untyped continuous variables (typology_cluster is NaN):
      Surfaces the weighted distribution without rendering a verdict.
      representative_score = weighted mean percentile (always populated).
      representative_raw   = None (native-unit means deferred per register).
      coherence            = 'concentrated' | 'spread' | 'split' via classify_dispersion()
                             (core share, not IQR -- see classify_dispersion for the mechanism).
      detail               = {spread, iqr, p10, p25, p75, p90, core_share, window_lo,
                             window_hi, unit: 'percentile'}
                             (spread = p90-p10, retained for B6 modality + histogram labels;
                             iqr/p25/p75 are secondary diagnostics, no longer coherence inputs).
      status               = 'ok' (the fallback's untyped-ness is carried by
                             method='distribution_only', not status; Pin 1
                             vocabulary is {ok, outside_active_domain, no_data, not_areal,
                             low_coverage}).

    extreme — carrier-basin selection for a genuinely non-areal variable (currently unused;
    river_area moved to the area_weighted branch above, WO_dominant-basin-scope-fix --
    _B5_EXTREME_VARS is empty but the path is left in place):
      Selects the basin carrying the maximum score (monotone with raw value).
      representative_score = carrier basin's percentile score.
      representative_raw   = carrier basin's raw value (native units).
      coherence            = None.
      detail               = {dominant_hybas_id}.
      status               = 'ok'.

    Companion rows (second return value): one row per {variable, basin} for
    distribution_only variables — the full weighted distribution so any quantile
    is recoverable downstream.

    Parameters
    ----------
    basin_set  : DataFrame — hybas_id as index (or column), weight column
    matrix_df  : DataFrame — hybas_id as index; continuous position scores
    raw_df     : DataFrame — hybas_id as index; raw values including river_area
    meta_df    : DataFrame — api_key as index; columns include band, kind,
                             typology_cluster

    Returns
    -------
    (rows, companion_rows) where:
      rows          : list of make_row dicts
      companion_rows: list of {variable, hybas_id, weight, score} dicts
                      (one per basin for each distribution_only variable)
    """
    if 'hybas_id' in basin_set.columns:
        basin_set = basin_set.set_index('hybas_id')
    basin_set.index = basin_set.index.astype('int64')
    matrix_df = matrix_df.copy()
    matrix_df.index = matrix_df.index.astype('int64')
    raw_df = raw_df.copy()
    raw_df.index = raw_df.index.astype('int64')

    joined = basin_set[['weight']].join(matrix_df, how='inner')

    untyped_meta = meta_df[
        (meta_df['kind'] == 'continuous') &
        meta_df['typology_cluster'].isna()
    ]
    untyped_vars = [v for v in untyped_meta.index if v in joined.columns]

    extreme_meta = meta_df[meta_df['typology_cluster'] == 'local-anomaly']
    extreme_vars = [v for v in _B5_EXTREME_VARS
                    if v in joined.columns and v in extreme_meta.index]

    rows           = []
    companion_rows = []

    # ── distribution_only ──
    for var in untyped_vars:
        band = str(untyped_meta.loc[var, 'band'])
        col  = pd.to_numeric(joined[var], errors='coerce')
        w    = joined['weight']
        mask = col.notna()

        scores = col[mask].values.astype(float)
        wts    = w[mask].values.astype(float)
        n      = int(mask.sum())
        cov    = float(wts.sum())

        if n == 0 or cov == 0:
            rows.append(make_row(
                variable=var, band=band,
                method='distribution_only', unit_type='basin', n_units=n,
                representative_score=None, representative_raw=None,
                coverage=0.0, status='no_data', coherence=None,
            ))
            continue

        wts_norm = wts / cov
        wmean    = round(float(np.dot(scores, wts_norm)), 2)
        p10_raw  = weighted_quantile(scores, wts_norm, 0.10)
        p90_raw  = weighted_quantile(scores, wts_norm, 0.90)
        p25_raw  = weighted_quantile(scores, wts_norm, 0.25)
        p75_raw  = weighted_quantile(scores, wts_norm, 0.75)
        spread   = round(p90_raw - p10_raw, 2)
        iqr      = round(p75_raw - p25_raw, 2)
        p10      = round(p10_raw, 2)
        p90      = round(p90_raw, 2)
        p25      = round(p25_raw, 2)
        p75      = round(p75_raw, 2)

        coherence, core_share, window_lo, window_hi = classify_dispersion(scores, wts_norm)
        rows.append(make_row(
            variable=var, band=band,
            method='distribution_only', unit_type='basin', n_units=n,
            representative_score=wmean, representative_raw=None,
            coverage=round(cov, 4), status='ok', coherence=coherence,
            detail={'spread': spread, 'iqr': iqr, 'p10': p10, 'p25': p25, 'p75': p75, 'p90': p90,
                    'core_share': round(core_share, 4), 'window_lo': window_lo, 'window_hi': window_hi,
                    'unit': 'percentile'},
        ))

        for hid, score, wt in zip(joined.index[mask], scores, w[mask].values):
            companion_rows.append({
                'variable': var,
                'hybas_id': int(hid),
                'weight':   round(float(wt), 6),
                'score':    round(float(score), 4),
            })

    # ── extreme ──
    for var in extreme_vars:
        band = str(extreme_meta.loc[var, 'band'])
        col  = pd.to_numeric(joined[var], errors='coerce')
        w    = joined['weight']
        mask = col.notna()
        n    = int(mask.sum())
        cov  = float(w[mask].sum())

        if n == 0:
            rows.append(make_row(
                variable=var, band=band,
                method='extreme', unit_type='basin', n_units=n,
                representative_score=None, representative_raw=None,
                coverage=0.0, status='no_data', coherence=None,
            ))
            continue

        carrier_id    = int(col.idxmax())
        carrier_score = round(float(col.loc[carrier_id]), 2)
        carrier_raw   = (round(float(raw_df.loc[carrier_id, var]), 3)
                         if var in raw_df.columns else None)

        rows.append(make_row(
            variable=var, band=band,
            method='extreme', unit_type='basin', n_units=n,
            representative_score=carrier_score,
            representative_raw=carrier_raw,
            coverage=round(cov, 4), status='ok', coherence=None,
            units=(meta_df.loc[var, 'units'] if var in meta_df.index else None),
            detail={'dominant_hybas_id': carrier_id},
        ))

    return rows, companion_rows


# ── WO10: B6 modality post-pass ───────────────────────────────────────────────

_MODALITY_GAP      = 0.50   # gap threshold as fraction of spread — provisional
_MIN_REGIME_WEIGHT = 0.20   # minimum weight on each side to count as a regime


def detect_modality(scores, weights_norm, spread,
                    modality_gap=_MODALITY_GAP,
                    min_regime_weight=_MIN_REGIME_WEIGHT):
    """
    Detect unimodal vs two_regime distribution.

    De-closured from step3 Cell 27 detect_modality.  Consumes only what it
    computes; the notebook's endorheic_set is used for seam-alignment reporting
    only (not detection) and is therefore not reproduced here.

    Parameters
    ----------
    scores, weights_norm : np.array — notna-filtered; weights_norm sums to 1
    spread               : float — p90 - p10 (precomputed)

    Returns
    -------
    (modality, evidence)
      modality : 'two_regime' | 'unimodal'
      evidence : dict or None
        keys: gap_size, threshold, split_between,
              left_weight, right_weight, left_center, right_center,
              n_left, n_right
    """
    if len(scores) < 2 or spread == 0.0:
        return 'unimodal', None

    idx      = np.argsort(scores)
    s_sorted = scores[idx]
    w_sorted = weights_norm[idx]

    threshold = modality_gap * spread
    best      = None
    best_gap  = 0.0

    for i in range(len(s_sorted) - 1):
        gap = float(s_sorted[i + 1] - s_sorted[i])
        if gap > threshold:
            lw = float(w_sorted[:i + 1].sum())
            rw = float(w_sorted[i + 1:].sum())
            if lw >= min_regime_weight and rw >= min_regime_weight and gap > best_gap:
                best_gap = gap
                lc = float(np.dot(s_sorted[:i + 1],     w_sorted[:i + 1]     / lw))
                rc = float(np.dot(s_sorted[i + 1:],     w_sorted[i + 1:]     / rw))
                best = {
                    'gap_size':      round(gap, 2),
                    'threshold':     round(threshold, 2),
                    'split_between': (round(float(s_sorted[i]),     2),
                                      round(float(s_sorted[i + 1]), 2)),
                    'left_weight':   round(lw, 4),
                    'right_weight':  round(rw, 4),
                    'left_center':   round(lc, 2),
                    'right_center':  round(rc, 2),
                    'n_left':        i + 1,
                    'n_right':       len(s_sorted) - i - 1,
                }

    if best is not None:
        return 'two_regime', best
    return 'unimodal', None


def apply_modality(rows, basin_set, matrix_df,
                   modality_gap=_MODALITY_GAP,
                   min_regime_weight=_MIN_REGIME_WEIGHT):
    """
    B6 post-pass: overlay modality detection on distribution-bearing rows.

    Runs after B1 (area_weighted) and B5 (distribution_only).  Mutates each row
    dict in-place; returns the same list plus the regimes companion table.

    Determination (WO10):
    - modality ∈ {unimodal, two_regime} on every distribution-bearing row
      (never null — B6 always renders a verdict for continuous rows it covers)
    - score_suppressed=True ONLY when B6 is the reason the score is null
      (concentrated row that turned out to be two_regime); not set for spread
      rows that are also two_regime (score was already null for spread)
    - suppressed value preserved in detail['suppressed_score'] (not discarded)
    - endorheic_set: seam-alignment reporting only in the notebook; not reproduced

    Parameters
    ----------
    rows      : list of make_row dicts from B1 + B5
    basin_set : DataFrame — hybas_id as index (or column), weight column
    matrix_df : DataFrame — hybas_id as index; percentile score columns

    Returns
    -------
    (rows, regimes_companion) where regimes_companion is a list of dicts:
      {variable, regime_id, regime_center, regime_weight, n_basins, coverage_weight}
    """
    if 'hybas_id' in basin_set.columns:
        basin_set = basin_set.set_index('hybas_id')
    basin_set.index = basin_set.index.astype('int64')
    matrix_df = matrix_df.copy()
    matrix_df.index = matrix_df.index.astype('int64')

    joined = basin_set[['weight']].join(matrix_df, how='inner')

    regimes_companion = []

    for row in rows:
        var    = row['variable']
        spread = float(row.get('detail', {}).get('spread') or 0.0)

        if var not in joined.columns or spread == 0.0:
            row['modality'] = 'unimodal'
            continue

        col  = pd.to_numeric(joined[var], errors='coerce')
        w    = joined['weight']
        mask = col.notna()
        n    = int(mask.sum())

        if n < 2:
            row['modality'] = 'unimodal'
            continue

        scores = col[mask].values.astype(float)
        wts    = w[mask].values.astype(float)
        cov    = float(wts.sum())
        if cov == 0.0:
            row['modality'] = 'unimodal'
            continue
        wts_norm = wts / cov

        modality, evidence = detect_modality(
            scores, wts_norm, spread,
            modality_gap=modality_gap,
            min_regime_weight=min_regime_weight,
        )
        row['modality'] = modality

        if modality == 'two_regime' and evidence is not None:
            # Suppressed-score: only when B6 is the reason (was concentrated)
            if row.get('representative_score') is not None:
                row['detail']['suppressed_score'] = row['representative_score']
                row['representative_score']        = None
                row['score_suppressed']            = True

            # Regime breakdown in detail (bounded spatial expansion, §6)
            row['detail']['regimes'] = [
                {'id': 0, 'center': evidence['left_center'],
                 'weight': evidence['left_weight']},
                {'id': 1, 'center': evidence['right_center'],
                 'weight': evidence['right_weight']},
            ]

            # Companion table
            cov_weight = float(row.get('coverage', 1.0))
            for regime_id, center_key, weight_key, n_key in [
                    (0, 'left_center',  'left_weight',  'n_left'),
                    (1, 'right_center', 'right_weight', 'n_right')]:
                regimes_companion.append({
                    'variable':        var,
                    'regime_id':       regime_id,
                    'regime_center':   evidence[center_key],
                    'regime_weight':   evidence[weight_key],
                    'n_basins':        evidence[n_key],
                    'coverage_weight': cov_weight,
                })

    return rows, regimes_companion


# ── WO6: B1 area_weighted ─────────────────────────────────────────────────────


def aggregate_b1(basin_set, matrix_df, meta_df,
                 core_share_cutoff=_CORE_SHARE_CUTOFF,
                 zero_fraction_threshold=0.20,
                 zero_coverage_threshold=0.90,
                 resolver_year=None) -> list:
    """
    Block 1: area-weighted coherence aggregation for continental-gradient and
    scale-dependent continuous variables.

    For each variable:
      - weight = basin_set weight (fraction of buffer area)
      - scores = global-percentile scores from matrix_df
      - null scores dropped; surviving weights renormalized → coverage
      - weight_at_zero = fraction of total buffer weight at score 0.0
      - coherence: 'concentrated' | 'spread' | 'split' via classify_dispersion()
        (core share -- the densest window's weighted share on the global percentile
        axis -- drives concentrated/spread; split is layered on top for a large tie
        plus a real separate population. See classify_dispersion for the mechanism
        and WO_dispersion-tag-revision for why this replaced weighted IQR.)
      - outside_active_domain guard: if zero_fraction >= threshold AND
        weight_at_zero >= zero_coverage_threshold

    representative_raw is always None — native-unit means are deferred.

    B1 emits all rows with non-null score for 'concentrated'/'split' rows, including
    those B6 marks two_regime. Those rows are correct B6 inputs; B6 (WO10) owns the
    score-nulling and modality field. This function does NOT interact with B6 — it
    is the first pass only.

    Parameters
    ----------
    basin_set  : DataFrame — hybas_id as index (or column), weight column
    matrix_df  : DataFrame — hybas_id as index; continuous position scores
    meta_df    : DataFrame — api_key as index; columns include band,
                             typology_cluster, kind, zero_fraction
    core_share_cutoff      : float — T; concentrated/spread boundary on core share,
                             default 0.65 (provisional, see classify_dispersion)
    zero_fraction_threshold: float — catalog threshold for zero-aware vars (default 0.20)
    zero_coverage_threshold: float — outside_active_domain guard (default 0.90)

    Returns
    -------
    list of make_row dicts — one per B1 variable, in meta_df order
    """
    if 'hybas_id' in basin_set.columns:
        basin_set = basin_set.set_index('hybas_id')
    basin_set.index = basin_set.index.astype('int64')
    matrix_df = matrix_df.copy()
    matrix_df.index = matrix_df.index.astype('int64')

    joined = basin_set[['weight']].join(matrix_df, how='inner')

    b1_meta     = meta_df[
        (meta_df['kind'] == 'continuous') &
        (meta_df['typology_cluster'].isin(_BLOCK1_CLUSTERS))
    ]
    block1_vars = [v for v in b1_meta.index if v in joined.columns and v not in _B1_EXCLUDE]

    rows = []
    for api_key in block1_vars:
        col  = pd.to_numeric(joined[api_key], errors='coerce')
        w    = joined['weight']
        mask = col.notna()

        scores = col[mask].values.astype(float)
        wts    = w[mask].values.astype(float)

        n        = int(mask.sum())
        coverage = float(wts.sum())

        band = str(b1_meta.loc[api_key, 'band'])
        zf   = _parse_zf(b1_meta.loc[api_key].get('zero_fraction'))

        if n == 0 or coverage == 0:
            rows.append(make_row(
                variable=api_key, band=band,
                method='area_weighted', unit_type='basin', n_units=n,
                representative_score=None, representative_raw=None,
                coverage=0.0, status='no_data',
            ))
            continue

        wts_norm       = wts / coverage
        weight_at_zero = round(float(wts[scores == 0.0].sum()), 4)

        wmean   = round(float(np.dot(scores, wts_norm)), 2)
        p10_raw = weighted_quantile(scores, wts_norm, 0.10)
        p90_raw = weighted_quantile(scores, wts_norm, 0.90)
        p25_raw = weighted_quantile(scores, wts_norm, 0.25)
        p75_raw = weighted_quantile(scores, wts_norm, 0.75)
        spread  = round(p90_raw - p10_raw, 2)   # p10–p90 span — kept for B6 modality + hist labels
        iqr     = round(p75_raw - p25_raw, 2)   # middle-half span — secondary diagnostic only now
        p10     = round(p10_raw, 2)
        p90     = round(p90_raw, 2)
        p25     = round(p25_raw, 2)
        p75     = round(p75_raw, 2)

        if (zf is not None
                and zf >= zero_fraction_threshold
                and weight_at_zero >= zero_coverage_threshold):
            status_val = 'outside_active_domain'
            coherence  = None
            rep_score  = None
            core_share, window_lo, window_hi = None, None, None
        else:
            status_val = 'ok'
            rep_score  = wmean
            coherence, core_share, window_lo, window_hi = classify_dispersion(
                scores, wts_norm, cutoff=core_share_cutoff)

        hist_b = _weighted_histogram(scores, wts, unit_type='basin')
        if hist_b is not None:
            hist_b.update({
                'resolver_year': resolver_year,
                'band_t_from':   None,
                'band_t_to':     None,
            })
        rows.append(make_row(
            variable=api_key, band=band,
            method='area_weighted',
            unit_type='basin', n_units=n,
            representative_score=rep_score,
            representative_raw=None,
            coverage=round(coverage, 4),
            status=status_val,
            coherence=coherence,
            weight_at_zero=weight_at_zero,
            detail={
                'spread':       spread,
                'iqr':          iqr,
                'p10':          p10,
                'p25':          p25,
                'p75':          p75,
                'p90':          p90,
                'core_share':   round(core_share, 4) if core_share is not None else None,
                'window_lo':    window_lo,
                'window_hi':    window_hi,
                'unit':         'percentile',
                'distribution': hist_b,
            },
        ))

    return rows


# ── Single-basin raw-value backfill (Karl's browser review, 2026-08-12) ────────

def _backfill_single_basin_raw(rows, hybas_id, raw_df, meta_df):
    """
    n_units==1 post-pass, called only when basin_set has exactly one row (the only caller
    is single_basin_signature() -- reached directly for a basin lookup, a basin-ring core,
    or a basin-ring member click, all via /api/areas?type=single_basin).

    B1 (area_weighted) and B5's distribution_only branch never compute
    representative_raw -- deliberately deferred for the multi-basin case (a native-unit
    weighted mean is a harder problem there). But there is no aggregation to defer for a
    single basin: the raw value is just that basin's own column, already sitting in raw_df
    from attach_values(). This backfills it directly -- a lookup, not a computation.

    Also clears 'coherence' ('concentrated'/'spread'/'split') on these same rows: at n=1,
    p10/p90 collapse to the single score and core_share is trivially 1.0 (one point
    always fills any window), so 'concentrated' was firing unconditionally and never
    carried real signal.

    Deliberately NOT touched: status, representative_score, the zero-fraction
    outside_active_domain guard (B1's own domain-validity check, real regardless of n), and
    B6 modality (skipped entirely for n=1 by the caller, not run_modality=False here) --
    those are meaningful independent of basin count and stay exactly as B1/B5 computed them.
    B2 (dominant_basin) and B5's extreme branch are untouched too: both already populate
    representative_raw (their whole method is "pick one carrier basin"), and neither ever
    sets coherence.

    Parameters
    ----------
    rows     : list of make_row dicts (B1 + B5 rows; mutated in place)
    hybas_id : int -- the single basin's ID
    raw_df   : DataFrame -- hybas_id as index; native-unit raw value columns, keyed by
               api_key (the persist view already aliases db_col -> api_key), not db_col
    meta_df  : DataFrame -- api_key as index; used only as a validity check (var in index)

    Returns
    -------
    The same list, mutated in place (returned for call-site convenience).
    """
    for row in rows:
        if row['method'] not in ('area_weighted', 'distribution_only'):
            continue
        var = row['variable']
        if row['representative_raw'] is None and row['status'] == 'ok':
            # raw_df's columns are already the friendly api_key names, not db_col -- the
            # persist view aliases them (confirmed directly: db_col='ele_mt_smx' but
            # raw_df's column is 'elev_max').
            if var in raw_df.columns and hybas_id in raw_df.index:
                v = raw_df.loc[hybas_id, var]
                if pd.notna(v):
                    row['representative_raw'] = round(float(v), 3)
                    if row['units'] is None and var in meta_df.index:
                        row['units'] = meta_df.loc[var, 'units']
        row['coherence'] = None
    return rows


def _suppress_low_n_coherence(rows, n_units, min_basins=_MIN_COHERENT_BASINS):
    """
    Clears the coherence badge ('concentrated'/'spread'/'split') on B1/B5 rows when
    n_units < min_basins. Below _MIN_COHERENT_BASINS, core_share is empirically pinned near
    1.0 regardless of the underlying values -- too few points for a δ=15 window to miss --
    see _MIN_COHERENT_BASINS's own comment for the live confirmation. n_units==1 is a
    stricter, mathematically exact case of the same problem (core_share is always exactly
    1.0) and is handled by _backfill_single_basin_raw instead, which also backfills
    representative_raw for that one basin -- that backfill doesn't generalize past n=1, so
    this function only clears coherence, nothing else.

    Parameters
    ----------
    rows     : list of make_row dicts (B1 + B5 rows; mutated in place)
    n_units  : int -- basin count for this scope
    min_basins : int -- floor below which coherence is cleared (default _MIN_COHERENT_BASINS)

    Returns
    -------
    The same list, mutated in place (returned for call-site convenience).
    """
    if n_units >= min_basins:
        return rows
    for row in rows:
        if row['method'] in ('area_weighted', 'distribution_only'):
            row['coherence'] = None
    return rows


# ── WO11b: assembly ───────────────────────────────────────────────────────────

def _areal_signature_from_basin_set(
    basin_set, level, conn,
    *,
    scope,
    shortfall,
    geom_wkt=None,
    lat=None,
    lon=None,
    radius_km=None,
    bands=None,
    from_year=None,
    to_year=None,
    include_detail=False,
    run_modality=True,
    resolver_year=None,
    hyde_distribution=True,
):
    """
    Shared aggregation pipeline for any resolver that produces a weighted basin set.

    Callers handle their own resolver step and scope dict, then delegate
    here. The B1–B6 + Band T path is identical across all scope types.

    For Band T: pass geom_wkt when the query area is a fixed polygon (basin or
    polity). Pass lat/lon/radius_km when it is a circular buffer.
    """
    if level not in _CATALOG_CACHE:
        _CATALOG_CACHE[level] = load_catalog(level=level)
    meta_df = _CATALOG_CACHE[level]
    table   = _LEVEL_TABLE[level]
    view    = _LEVEL_VIEW[level]

    # ── 2. Attach values ─────────────────────────────────────────────────────
    matrix_df, class_id_df, raw_df = attach_values(
        basin_set, meta_df, conn, table, view,
    )

    # ── 3. Basin path: B1–B5 ─────────────────────────────────────────────────
    b1_rows = aggregate_b1(basin_set, matrix_df, meta_df, resolver_year=resolver_year)
    b2_rows = aggregate_b2(basin_set, matrix_df, raw_df, meta_df)
    if scope.get('type') in _B2_NOT_AREAL_SCOPES:
        _mark_b2_not_areal(b2_rows)
    b3_rows = aggregate_b3(basin_set, matrix_df, class_id_df, meta_df)
    b4_rows = aggregate_b4(basin_set, raw_df)
    b5_rows, _ = aggregate_b5(basin_set, matrix_df, raw_df, meta_df)

    # ── 4. B6 modality post-pass (B1 + B5 distribution rows only) ────────────
    if run_modality:
        apply_modality(b1_rows + b5_rows, basin_set, matrix_df)

    # Single-basin sets (n_units==1): backfill representative_raw and clear the meaningless
    # coherence badge on B1/B5 rows -- see _backfill_single_basin_raw()'s own docstring.
    # n_units 2..(_MIN_COHERENT_BASINS-1): same coherence problem, empirically confirmed
    # rather than mathematically forced -- see _MIN_COHERENT_BASINS's own comment.
    n_units = len(basin_set)
    if n_units == 1:
        bs_indexed = basin_set.set_index('hybas_id') if 'hybas_id' in basin_set.columns else basin_set
        hybas_id = int(bs_indexed.index[0])
        _backfill_single_basin_raw(b1_rows + b5_rows, hybas_id, raw_df, meta_df)
    elif n_units < _MIN_COHERENT_BASINS:
        _suppress_low_n_coherence(b1_rows + b5_rows, n_units)

    basin_rows = b1_rows + b2_rows + b3_rows + b4_rows + b5_rows

    # Band filter: rows carry their catalog band letter; bands=None keeps all of A-E.
    if bands is not None:
        basin_rows = [r for r in basin_rows if r['band'] in bands]

    # Raw DB column name alongside the friendly api_key -- static catalog lookup, same for
    # every scope type (Karl's browser review, 2026-08-12: "runoff (run_mm_syr)").
    for row in basin_rows:
        row['db_col'] = meta_df.loc[row['variable'], 'db_col'] \
            if row['variable'] in meta_df.index else None
        row['friendly_name'] = meta_df.loc[row['variable'], 'friendly_name'] \
            if row['variable'] in meta_df.index else None

    # ── 5. Band T path (gated on span presence) ───────────────────────────────
    want_t    = (bands is None or 'T' in bands)
    have_span = from_year is not None and to_year is not None
    run_t     = want_t and have_span

    t_result = aggregate_band_t(
        lat, lon, radius_km, from_year, to_year, conn,
        geom_wkt=geom_wkt, resolver_year=resolver_year, hyde_distribution=hyde_distribution,
    ) if run_t else None

    all_rows = basin_rows + (t_result.rows if run_t else [])

    # ── 6. Assemble payload ───────────────────────────────────────────────────
    active_bands = bands if bands is not None else _BASIN_BANDS + (['T'] if run_t else [])
    temporal     = {'from_year': from_year, 'to_year': to_year} if run_t else None

    # BasinATLAS always; Cliopatria when the query resolved a polity; the temporal sources as Band T decided.
    used    = ['basinatlas_v1'] + (['cliopatria'] if scope.get('type') == 'polity' else [])
    sources = source_registry.sources_block(
        t_result.decisions if run_t else (), used=used, notes=t_result.notes if run_t else None)

    return assemble_payload(
        all_rows, scope, shortfall,
        bands=active_bands,
        temporal=temporal,
        include_detail=include_detail,
        sources=sources,
    )


_CATALOG_CACHE = {}   # level (int) → meta_df; populated lazily on first call

_LEVEL_TABLE = {6: 'public.basin06',               8: 'public.basin08'}
_LEVEL_VIEW  = {6: 'public.v_basin06_persist_rev2', 8: 'public.v_basin08_persist_rev2'}
_BASIN_BANDS = list('ABCDE')


def areal_signature(
    lat, lon, radius_km,
    conn,
    level=6,
    bands=None,
    from_year=None,
    to_year=None,
    include_detail=False,
    hyde_distribution=True,
):
    """
    Full areal signature for a buffer scope.

    Build-once catalog is loaded lazily per level on first call and cached.

    Per-query pipeline
    ------------------
    1. resolve_buffer      → weighted basin set
    2. attach_values       → matrix_df, class_id_df, raw_df
    3. B1–B5 blocks        → basin-path rows (51 for Timbuktu)
    4. apply_modality      → B6 post-pass on B1+B5 distribution rows (in-place)
    5. aggregate_band_t    → Band T rows (gated: bands contains 'T' and span given)
    6. assemble_payload    → contract-shaped payload

    Parameters
    ----------
    lat, lon       : float — WGS-84 query point
    radius_km      : float — buffer radius
    conn           : psycopg3 connection
    level          : int   — 6 or 8
    bands          : list[str] or None — band letters to include; None = all
                     ('A'–'E' always; 'T' only when from_year+to_year are given)
    from_year      : int or None — Band T span start (CE)
    to_year        : int or None — Band T span end (CE)
    include_detail : bool — include detail sub-block in projected rows

    Returns
    -------
    dict — assemble_payload output:
        {scope, shortfall, bands, temporal, caveats, rows}
    """
    # ── 1. Resolve buffer ────────────────────────────────────────────────────
    level_str = f'{level:02d}'
    basin_set = resolve_buffer(lat, lon, radius_km, level_str, conn)
    shortfall = max(0.0, round(1.0 - float(basin_set['weight'].sum()), 6))

    scope = {
        'type':       'buffer',
        'lat':        lat,
        'lon':        lon,
        'radius_km':  radius_km,
        'level':      level,
        'n_units':    len(basin_set),
        'unit_type':  'basin',
        'member_ids': basin_set['hybas_id'].tolist(),
    }

    return _areal_signature_from_basin_set(
        basin_set, level, conn,
        scope=scope,
        shortfall=shortfall,
        lat=lat, lon=lon, radius_km=radius_km,
        bands=bands,
        from_year=from_year,
        to_year=to_year,
        include_detail=include_detail,
        hyde_distribution=hyde_distribution,
    )


# ── WO14: single-basin resolver + entry point ─────────────────────────────────

# ---- A point just outside every basin is moved to the nearest one (WO-10) ------------------------------------------
SNAP_M = 5000.0   # a point inside no basin but this close to one is moved to it (Karl, 19 Nov: 94% of populated places within 50 km)
SNAP_NUDGES_M = (3.0, 30.0, 300.0)   # how far inside the edge (metres) the moved point is put, so that ST_Contains holds

_SNAP_SQL = """
WITH p AS (SELECT ST_SetSRID(ST_MakePoint(%(lon)s, %(lat)s), 4326) AS g),
n AS (SELECT b.hybas_id, b.geom, p.g, ST_Distance(b.geom::geography, p.g::geography) AS d
      FROM {table} b, p WHERE b.geom && ST_Expand(p.g, %(deg)s) AND ST_DWithin(b.geom::geography, p.g::geography, %(m)s)
      ORDER BY b.geom <-> p.g LIMIT 1),
c AS (SELECT hybas_id, geom, d, ST_ClosestPoint(ST_Buffer(geom, -%(nudge_deg)s), g) AS q FROM n)
SELECT hybas_id, d, ST_Y(q), ST_X(q), q IS NOT NULL AND ST_Contains(geom, q) FROM c"""


def snap_to_basin(conn, lat, lon, level, max_m=None):
    """(hybas_id, metres moved, lat, lon of a point just inside that basin) for a point that lies in no basin but within
    max_m (SNAP_M) of one; None otherwise (nothing is near, or the point is on an edge: distance 0)."""
    table = _LEVEL_TABLE[level]
    m = SNAP_M if max_m is None else max_m
    deg = m / (111320.0 * max(math.cos(math.radians(lat)), 0.05))   # box in degrees so the spatial index is used; the exact test follows
    for nudge in SNAP_NUDGES_M:
        r = conn.execute(_SNAP_SQL.format(table=table), dict(lat=lat, lon=lon, m=m, deg=deg, nudge_deg=nudge / 111320.0)).fetchone()
        if r is None or r[1] == 0:
            return None
        if r[4]:
            return int(r[0]), float(r[1]), float(r[2]), float(r[3])
    return None


def resolve_point(lat, lon, level, conn):
    """(lat, lon, moved) for a query point. Inside a basin: the point itself, moved None. Within SNAP_M of one: the
    snapped point and a `point_moved` dict (hybas_id, distance_m, from, to, max_m). Otherwise NoBasinsError
    (reason 'no_basin_nearby', nearest_basin_km set)."""
    table = _LEVEL_TABLE[level]
    pt = f"ST_SetSRID(ST_MakePoint({float(lon)}, {float(lat)}), 4326)"
    if conn.execute(f"SELECT 1 FROM {table} WHERE ST_Contains(geom, {pt}) LIMIT 1").fetchone():
        return lat, lon, None
    snap = snap_to_basin(conn, lat, lon, level)
    if snap:
        hid, d, slat, slon = snap
        return slat, slon, {'hybas_id': hid, 'distance_m': round(d), 'max_m': int(SNAP_M),
                            'from': {'lat': lat, 'lon': lon}, 'to': {'lat': slat, 'lon': slon}}
    km = conn.execute(f"SELECT ST_Distance(geom::geography, {pt}::geography) / 1000.0 FROM {table} "
                      f"ORDER BY geom <-> {pt} LIMIT 1").fetchone()
    km = None if km is None else float(km[0])
    near = f' the nearest is {km:,.0f} km away.' if km is not None else ''
    raise NoBasinsError(f"No basin within {SNAP_M / 1000:g} km of this point;{near} It may be open water, "
                        "or outside BasinATLAS coverage (Antarctica, some islands).",
                        reason='no_basin_nearby', nearest_basin_km=None if km is None else round(km, 1))


def resolve_single_basin(lat, lon, level, conn):
    """
    Single-basin resolver: point → {hybas_id: 1.0}.

    Reuses the same ST_Contains / geom lookup the live /signature path uses,
    so the returned hybas_id is guaranteed to match v0.3's containing basin.
    Returns a one-row DataFrame with weight=1.0.
    Shortfall is 0 by definition — the query is the basin itself.
    """
    table = _LEVEL_TABLE[level]
    sql = f"""
    SELECT hybas_id
    FROM {table}
    WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint({lon}, {lat}), 4326))
    """
    df = pd.read_sql(sql, conn)
    if df.empty:
        raise NoBasinsError('No basin covers the given point location')
    df['hybas_id'] = df['hybas_id'].astype('int64')
    df['weight']   = 1.0
    return df


def band_t_geda_for_point(lat, lon, level, from_year, to_year, conn, permitted=None):
    """GEDA's Band T result (rows, decision, note) for the basin containing a point, for the public basin route.

    Runs the engine's GEDA block on the same polygon as single_basin_signature, so the numbers match
    /api/areas?scope=single_basin. Raises NoBasinsError when no basin covers the point."""
    table    = _LEVEL_TABLE[level]
    hybas_id = int(resolve_single_basin(lat, lon, level, conn)['hybas_id'].iloc[0])
    wkt      = conn.execute(f"SELECT ST_AsText(geom) FROM {table} WHERE hybas_id = {hybas_id}").fetchone()[0]
    return _band_t_geda(_band_t_query(lat, lon, 0, from_year, to_year, conn, wkt, None, permitted))


def band_t_lbda_for_point(lat, lon, level, from_year, to_year, conn, permitted=None):
    """LBDA's Band T result (rows, decision, note) for the basin containing a point, for the public basin route.

    As band_t_geda_for_point: the engine's LBDA block on the same polygon as single_basin_signature, so the numbers match
    /api/areas?scope=single_basin. Raises NoBasinsError when no basin covers the point."""
    table    = _LEVEL_TABLE[level]
    hybas_id = int(resolve_single_basin(lat, lon, level, conn)['hybas_id'].iloc[0])
    wkt      = conn.execute(f"SELECT ST_AsText(geom) FROM {table} WHERE hybas_id = {hybas_id}").fetchone()[0]
    return _band_t_lbda(_band_t_query(lat, lon, 0, from_year, to_year, conn, wkt, None, permitted))


def single_basin_signature(
    lat, lon,
    conn,
    level=6,
    bands=None,
    from_year=None,
    to_year=None,
    include_detail=False,
    hyde_distribution=True,
):
    """
    Areal signature for the single containing basin at a point.

    The resolver returns {hybas_id: 1.0}; every downstream block runs unchanged.
    Shortfall is 0.0 — the query is the basin, so no geographic absence is possible.

    Band T is supported: the basin polygon WKT is retrieved and passed through
    _areal_signature_from_basin_set to aggregate_band_t(geom_wkt=...), the same
    polygon path used by the polity resolver. Pass from_year + to_year to request
    Band T rows.

    Parameters
    ----------
    lat, lon       : float — WGS-84 query point
    conn           : psycopg3 connection
    level          : int   — 6 or 8
    bands          : list[str] or None — band letters; None = A–E only
    from_year      : int or None — Band T span start (CE)
    to_year        : int or None — Band T span end (CE)
    include_detail : bool

    Returns
    -------
    dict — {scope, shortfall, bands, temporal, caveats, rows}
    """
    table = _LEVEL_TABLE[level]

    # ── 1. Resolve single basin ───────────────────────────────────────────────
    basin_set = resolve_single_basin(lat, lon, level, conn)
    shortfall = 0.0
    hybas_id  = int(basin_set['hybas_id'].iloc[0])

    basin_geom_wkt = conn.execute(
        f"SELECT ST_AsText(geom) FROM {table} WHERE hybas_id = {hybas_id}"
    ).fetchone()[0]

    scope = {
        'type':      'single_basin',
        'lat':       lat,
        'lon':       lon,
        'level':     level,
        'hybas_id':  hybas_id,
        'n_units':   1,
        'unit_type': 'basin',
    }

    return _areal_signature_from_basin_set(
        basin_set, level, conn,
        scope=scope,
        shortfall=shortfall,
        geom_wkt=basin_geom_wkt,
        bands=bands,
        from_year=from_year,
        to_year=to_year,
        include_detail=include_detail,
        hyde_distribution=hyde_distribution,
    )


# ── WO17: basin-ring resolver + entry point ───────────────────────────────────

def _bearing(lat1, lon1, lat2, lon2):
    """Great-circle bearing from (lat1,lon1) to (lat2,lon2), 0=N clockwise, [0,360)."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(phi2)
    y = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def resolve_basin_ring(lat, lon, level, conn):
    """
    Basin-ring resolver: point → (center_df, ring_gdf).

    center_df : one-row DataFrame — hybas_id (int64), weight=1.0
    ring_gdf  : GeoDataFrame — one row per first-order adjacent basin:
                  hybas_id, sub_area_km2, shared_km,
                  neighbor_lat, neighbor_lon  (ST_PointOnSurface — guaranteed inside polygon),
                  border_mid_lat, border_mid_lon  (shared-edge midpoint),
                  border_bearing  (° to shared-edge midpoint, 0=N clockwise),
                  centroid_bearing  (° to neighbor interior point — diagnostic),
                  geometry  (neighbor polygon, SRID 4326)

    Shortfall = 0 by construction (ring is whole basins; no clipping).
    Coastal centres have fewer land neighbours — not special-cased, just noted.

    border_bearing is the operationally useful direction: where the crossing happens.
    centroid_bearing is retained for diagnostic comparison.

    Note (WO17): 486/16,397 L06 basins have centroids outside their own polygon.
    neighbor_lat/lon use ST_PointOnSurface so that single_basin_signature called on
    any ring neighbour always resolves to that neighbour's hybas_id, not an adjacent one.

    Parameters
    ----------
    lat, lon : float — WGS-84 query point
    level    : int   — 6 or 8
    conn     : psycopg3 connection

    Returns
    -------
    (center_df, ring_gdf)
    """
    table = _LEVEL_TABLE[level]

    row = conn.execute(f"""
        SELECT hybas_id,
               ST_Y(ST_Centroid(geom)) AS clat,
               ST_X(ST_Centroid(geom)) AS clon
        FROM {table}
        WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint({lon}, {lat}), 4326))
    """).fetchone()
    if row is None:
        raise NoBasinsError('No basin covers the given point location')
    center_id  = int(row[0])
    center_lat = float(row[1])
    center_lon = float(row[2])

    center_df = pd.DataFrame({'hybas_id': [center_id], 'weight': [1.0]})
    center_df['hybas_id'] = center_df['hybas_id'].astype('int64')

    ring_sql = f"""
    WITH center AS (
        SELECT geom FROM {table} WHERE hybas_id = {center_id}
    )
    SELECT
        b.hybas_id,
        b.sub_area                                                    AS sub_area_km2,
        b.geom,
        ST_Y(ST_PointOnSurface(b.geom))                               AS neighbor_lat,
        ST_X(ST_PointOnSurface(b.geom))                               AS neighbor_lon,
        ST_Y(ST_Centroid(ST_Intersection(b.geom, c.geom)))            AS border_mid_lat,
        ST_X(ST_Centroid(ST_Intersection(b.geom, c.geom)))            AS border_mid_lon,
        CASE
            WHEN ST_Dimension(ST_Intersection(b.geom, c.geom)) = 1
            THEN ROUND(
                (ST_Length(ST_Intersection(b.geom, c.geom)::geography) / 1000.0)::numeric, 2
            )
            ELSE 0.0
        END AS shared_km
    FROM {table} b, center c
    WHERE ST_Touches(b.geom, c.geom)
    ORDER BY b.sub_area DESC
    """
    ring_gdf = gpd.read_postgis(ring_sql, conn, geom_col='geom').rename_geometry('geometry')
    ring_gdf['hybas_id'] = ring_gdf['hybas_id'].astype('int64')

    ring_gdf['border_bearing'] = ring_gdf.apply(
        lambda r: _bearing(center_lat, center_lon, r['border_mid_lat'], r['border_mid_lon']),
        axis=1,
    )
    ring_gdf['centroid_bearing'] = ring_gdf.apply(
        lambda r: _bearing(center_lat, center_lon, r['neighbor_lat'], r['neighbor_lon']),
        axis=1,
    )

    return center_df, ring_gdf


def basin_ring_signature(
    lat, lon,
    conn,
    level=6,
    bands=None,
    from_year=None,
    to_year=None,
    include_detail=False,
    hyde_distribution=True,
):
    """
    Areal signature for a basin-ring neighbourhood: centre + first-order adjacents.

    Unlike buffer/polygon entry points, there is no meaningful aggregate across the
    ring — the per-neighbour comparison is the payload. Returns a centre signature
    and one signature per ring member, along with the ring geometry metadata
    (bearing, shared border length).

    Parameters
    ----------
    lat, lon       : float — WGS-84 query point
    conn           : psycopg3 connection
    level          : int   — 6 or 8
    bands          : list[str] or None — passed to each single_basin_signature call
    from_year      : int or None — Band T span start (CE)
    to_year        : int or None — Band T span end (CE)
    include_detail : bool

    Returns
    -------
    dict — {type, lat, lon, level, center, ring}
      center : single_basin_signature payload for the containing basin
      ring   : list of dicts, one per adjacent basin, each containing:
                 hybas_id, sub_area_km2, shared_km,
                 border_bearing, centroid_bearing,
                 neighbor_lat, neighbor_lon,
                 signature  (single_basin_signature payload)
    """
    center_df, ring_gdf = resolve_basin_ring(lat, lon, level, conn)

    center_sig = single_basin_signature(
        lat, lon, conn,
        level=level,
        bands=bands,
        from_year=from_year,
        to_year=to_year,
        include_detail=include_detail,
        hyde_distribution=hyde_distribution,
    )

    ring_members = []
    for _, nb in ring_gdf.iterrows():
        nb_lat = float(nb['neighbor_lat'])
        nb_lon = float(nb['neighbor_lon'])
        nb_sig = single_basin_signature(
            nb_lat, nb_lon, conn,
            level=level,
            bands=bands,
            from_year=from_year,
            to_year=to_year,
            include_detail=include_detail,
            hyde_distribution=hyde_distribution,
        )
        ring_members.append({
            'hybas_id':         int(nb['hybas_id']),
            'sub_area_km2':     float(nb['sub_area_km2']),
            'shared_km':        float(nb['shared_km']),
            'border_bearing':   round(float(nb['border_bearing']),   1),
            'centroid_bearing': round(float(nb['centroid_bearing']), 1),
            'neighbor_lat':     nb_lat,
            'neighbor_lon':     nb_lon,
            'signature':        nb_sig,
        })

    return {
        'type':  'basin_ring',
        'lat':   lat,
        'lon':   lon,
        'level': level,
        'center': center_sig,
        'ring':   ring_members,
    }


# ── WO20: polygon resolver + polity entry point ───────────────────────────────

def areal_signature_polygon(
    geom_wkt,
    conn,
    level=6,
    bands=None,
    from_year=None,
    to_year=None,
    include_detail=False,
    resolver_year=None,
    polity_id=None,
    scope_type='polity',
    hyde_distribution=True,
):
    """
    Full areal signature for a polygon geometry.

    The aggregation pipeline is identical to areal_signature (buffer); only the
    resolver differs. resolve_polygon returns basin_in_polity_fraction per basin;
    the marginal-exposure diagnostic is computed here and added to the scope
    block so downstream consumers can assess boundary leverage without a second
    query.

    Parameters
    ----------
    geom_wkt       : str  — WKT polygon (SRID 4326)
    conn           : psycopg3 connection
    level          : int  — 6 or 8
    bands          : list[str] or None — None = A–E (+ T if span given)
    from_year      : int or None — Band T span start (CE)
    to_year        : int or None — Band T span end (CE)
    include_detail : bool
    polity_id      : int or None — if provided and level=8, uses pre-built crosswalk
                     instead of live ST_Intersection; falls back to resolve_polygon
                     if the polity is not in the crosswalk (island/oceanic cases)
    scope_type     : str — scope['type'] label in the response. Default 'polity' is the
                     original, still-live caller (the Cliopatria polity branch); a
                     generic arbitrary-geometry caller should pass 'area' instead so its
                     response doesn't misdescribe itself. Cosmetic only -- doesn't affect
                     resolution or aggregation, both identical either way.

    Returns
    -------
    dict — {scope, shortfall, bands, temporal, caveats, rows}
    scope['marginal_exposure'] = {lt_50pct, lt_20pct}: sum of weights for
    basins where basin_in_polity_fraction < 0.5 / < 0.2 (describe, don't decide).
    """
    level_str = f'{level:02d}'
    if level == 8 and polity_id is not None:
        basin_set = resolve_crosswalk(polity_id, level, conn)
        if basin_set.empty:
            basin_set = resolve_polygon(geom_wkt, level_str, conn)
    else:
        basin_set = resolve_polygon(geom_wkt, level_str, conn)
    if basin_set.empty:
        raise NoBasinsError('No basins intersect this area', reason='no_basin_in_area')
    shortfall = max(0.0, round(1.0 - float(basin_set['weight'].sum()), 6))

    bif = basin_set['basin_in_polity_fraction']
    me_lt50 = float(basin_set.loc[bif < 0.5, 'weight'].sum())
    me_lt20 = float(basin_set.loc[bif < 0.2, 'weight'].sum())

    scope = {
        'type':              scope_type,
        'level':             level,
        'n_units':           len(basin_set),
        'unit_type':         'basin',
        'marginal_exposure': {
            'lt_50pct': round(me_lt50, 6),
            'lt_20pct': round(me_lt20, 6),
        },
    }

    payload = _areal_signature_from_basin_set(
        basin_set, level, conn,
        scope=scope,
        shortfall=shortfall,
        geom_wkt=geom_wkt,
        bands=bands,
        from_year=from_year,
        to_year=to_year,
        include_detail=include_detail,
        run_modality=False,
        resolver_year=resolver_year,
        hyde_distribution=hyde_distribution,
    )
    payload['modality_post_pass'] = 'skipped — not calibrated for polygon scale'
    return payload
