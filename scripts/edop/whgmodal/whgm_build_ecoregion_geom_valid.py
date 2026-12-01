"""Add gaz."Ecoregions2017".geom_valid: the stored geometry made valid once (69 of 847 are invalid in the source release:
Dinerstein et al. 2017, ring self-intersections), with a GiST index. `geom` is left as it is. Safe to re-run: only rows where
geom_valid is NULL are filled. Check: whgm_wo01_eco_repair_check.py (area, bounding box and parts unchanged by the repair).

Deploy: this column and index must exist on the server database before code that reads geom_valid runs there.
Usage: python -m scripts.edop.whgmodal.whgm_build_ecoregion_geom_valid
"""
import time

from scripts.shared.db_utils import db_connect

conn = db_connect()
t0 = time.perf_counter()
conn.execute('ALTER TABLE gaz."Ecoregions2017" ADD COLUMN IF NOT EXISTS geom_valid geometry(MultiPolygon, 4326)')
n = conn.execute('UPDATE gaz."Ecoregions2017" SET geom_valid = ST_Multi(CASE WHEN ST_IsValid(geom) THEN geom ELSE ST_MakeValid(geom) END) WHERE geom_valid IS NULL').rowcount
conn.execute('CREATE INDEX IF NOT EXISTS idx_ecoregions2017_geom_valid ON gaz."Ecoregions2017" USING gist (geom_valid)')
conn.commit()
conn.execute('VACUUM ANALYZE gaz."Ecoregions2017"') if conn.autocommit else None
print(f'{n} rows filled in {time.perf_counter() - t0:.1f}s')
print(conn.execute('SELECT count(*), count(*) FILTER (WHERE ST_IsValid(geom_valid)), count(*) FILTER (WHERE geom_valid IS NULL), '
                   'count(*) FILTER (WHERE GeometryType(geom_valid) <> \'MULTIPOLYGON\') FROM gaz."Ecoregions2017"').fetchone(),
      '(rows, valid, null, not multipolygon)')
print(conn.execute("SELECT pg_size_pretty(pg_total_relation_size('gaz.\"Ecoregions2017\"'))").fetchone()[0], 'table with indexes')
