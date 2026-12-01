"""whgm WO-01: read-only check of ST_MakeValid on the 69 invalid gaz."Ecoregions2017" polygons.

Per polygon: planar area (degrees squared) of the stored geometry, of the repaired one and the source shapefile's SHAPE_AREA;
geography area of the repaired one; vertex counts; bounding box equal or not; geometry type after repair; whether the repaired
geometry is valid. Writes nothing to the database. Output: output/edop/whgmodal/wo01/eco_repair_check.csv
"""
from pathlib import Path

import pandas as pd

from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]
SQL = """
SELECT eco_id, eco_name, ST_NPoints(geom), ST_NPoints(ST_MakeValid(geom)),
       ST_Area(geom), ST_Area(ST_MakeValid(geom)), shape_area,
       ST_Area(ST_MakeValid(geom)::geography) / 1e6,
       ST_Envelope(geom) ~= ST_Envelope(ST_MakeValid(geom)),
       GeometryType(ST_MakeValid(geom)), ST_IsValid(ST_MakeValid(geom)), ST_NumGeometries(geom), ST_NumGeometries(ST_MakeValid(geom))
FROM gaz."Ecoregions2017" WHERE NOT ST_IsValid(geom) ORDER BY eco_id"""
cols = ['eco_id', 'name', 'pts_before', 'pts_after', 'area_stored', 'area_repaired', 'area_source_attr', 'km2_repaired',
        'bbox_same', 'type_after', 'valid_after', 'parts_before', 'parts_after']
df = pd.DataFrame(db_connect().execute(SQL).fetchall(), columns=cols)
for c in ('area_stored', 'area_repaired', 'area_source_attr', 'km2_repaired'):
    df[c] = df[c].astype(float)
df['repaired_vs_stored_pct'] = (df.area_repaired / df.area_stored - 1) * 100
df['repaired_vs_source_pct'] = (df.area_repaired / df.area_source_attr - 1) * 100
df['stored_vs_source_pct'] = (df.area_stored / df.area_source_attr - 1) * 100
df.to_csv(ROOT / 'output/edop/whgmodal/wo01/eco_repair_check.csv', index=False)
print(len(df), 'polygons | all valid after:', bool(df.valid_after.all()), '| bbox unchanged:', int(df.bbox_same.sum()), '| types after:', df.type_after.value_counts().to_dict())
print('parts before/after changed:', int((df.parts_before != df.parts_after).sum()))
for c in ('repaired_vs_stored_pct', 'repaired_vs_source_pct', 'stored_vs_source_pct'):
    print(f'{c}: min {df[c].min():.4f}  median {df[c].median():.4f}  max {df[c].max():.4f}  (abs max {df[c].abs().max():.4f})')
print('pts change: min %d median %d max %d' % ((df.pts_after - df.pts_before).min(), (df.pts_after - df.pts_before).median(), (df.pts_after - df.pts_before).max()))
print(df.reindex(df.repaired_vs_source_pct.abs().sort_values(ascending=False).index).head(8)[['eco_id', 'name', 'repaired_vs_stored_pct', 'repaired_vs_source_pct', 'stored_vs_source_pct', 'parts_before', 'parts_after']].round(4).to_string(index=False))
