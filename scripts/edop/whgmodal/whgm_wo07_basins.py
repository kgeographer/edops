"""whgm WO-07, item 3: the trial's Level 8 basins. The 30 places' basins (places.csv) first, then a spread: for each of the
nine HydroBASINS regions (the id's first digit) and five classes of area (quintiles over all Level 8 basins), basins in
md5 order of their id, until there are 200 in all. Deterministic, so the laptop and the server build the same set.
Writes output/edop/whgmodal/wo07/basins.txt (one id a line)."""
import pandas as pd
from app.db.connection import db_connect

N = 200
OUT = 'output/edop/whgmodal/wo07/basins.txt'

if __name__ == '__main__':
    conn = db_connect()
    first = [int(h) for h in pd.read_csv('output/edop/whgmodal/wo07/places.csv')['l8']]
    d = pd.DataFrame(conn.execute('SELECT hybas_id::bigint, sub_area::float8, coast, md5(hybas_id::bigint::text) '
                                  'FROM public.basin08').fetchall(), columns=['hid', 'area', 'coast', 'md5'])
    d['region'] = d['hid'].astype(str).str[0]
    d['area_class'] = pd.qcut(d['area'], 5, labels=False)
    d = d[~d['hid'].isin(first)].sort_values('md5')
    d['k'] = d.groupby(['region', 'area_class']).cumcount()          # round-robin over the 45 cells
    spread = d.sort_values(['k', 'region', 'area_class'])['hid'].head(N - len(first)).tolist()
    ids = first + spread
    open(OUT, 'w').write('\n'.join(map(str, ids)) + '\n')
    s = d[d['hid'].isin(spread)]
    print(f'{len(ids)} basins: {len(first)} places, {len(spread)} spread')
    print('spread by region:', s['region'].value_counts().sort_index().to_dict())
    print('spread by area class:', s['area_class'].value_counts().sort_index().to_dict(), '| coastal:', int((s['coast'] == 1).sum()))
    print('area quintile edges (km2):', [round(x) for x in pd.qcut(d['area'], 5, retbins=True)[1]])
