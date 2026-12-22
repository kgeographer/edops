"""whgm WO-04 item 6: the rebuild script, run on two basins in a schema of its own. The real store is only read."""
import pytest

from app.db.connection import db_connect
from scripts.edop.whgmodal import whgm_wo04_build_store as B

SCHEMA = 'profile_test'
COLUMNS = {'basin_facts': 'hybas_id', 'neighbours': 'hybas_id, ord', 'flow': 'hybas_id, nb_id', 'eco_shares': 'hybas_id, ord',
           'river_lengths': 'hybas_id, ord_flow'}


def rows(conn, schema, table, ids):
    return conn.execute(f'SELECT to_jsonb(t) FROM {schema}.{table} t WHERE level = 6 AND hybas_id = ANY(%s) ORDER BY {COLUMNS[table]}',
                        (ids,)).fetchall()


@pytest.fixture(scope='module')
def built():
    with db_connect() as conn:
        # Tbilisi and Cusco
        points = [(h, lat, lon) for lat, lon in ((41.72, 44.79), (-13.53, -71.97)) for (h,) in conn.execute(
            'SELECT hybas_id FROM public.basin06 WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint(%s, %s), 4326))', (lon, lat))]
        points = [(h, *conn.execute('SELECT ST_Y(p), ST_X(p) FROM (SELECT ST_PointOnSurface(geom) p FROM public.basin06 '
                                    'WHERE hybas_id = %s) q', (h,)).fetchone()) for h, _, _ in points]
        mp = pytest.MonkeyPatch()
        mp.setattr(B, 'SCHEMA', SCHEMA)
        mp.setattr(B, 'basin_points', lambda conn, trial: points)
        conn.execute(f'DROP SCHEMA IF EXISTS {SCHEMA} CASCADE')
        try:
            B.build(conn, 6)
            yield conn, [h for h, _, _ in points]
        finally:
            conn.rollback()
            conn.execute(f'DROP SCHEMA IF EXISTS {SCHEMA} CASCADE')
            conn.commit()
            mp.undo()


@pytest.mark.parametrize('table', list(COLUMNS))
def test_a_rebuilt_table_matches_the_store(built, table):
    conn, ids = built
    got = rows(conn, SCHEMA, table, ids)
    assert got and got == rows(conn, 'profile', table, ids)


def test_each_table_is_stamped(built):
    conn, _ = built
    stamps = conn.execute(f'SELECT table_name, n_rows, code_commit, sources FROM {SCHEMA}.build').fetchall()
    assert {s[0] for s in stamps} == set(COLUMNS) and all(n and c and src for _, n, c, src in stamps)


def test_one_table_can_be_rebuilt_alone(built):
    conn, ids = built
    others = {t: rows(conn, SCHEMA, t, ids) for t in COLUMNS}
    conn.execute(f'DELETE FROM {SCHEMA}.flow')
    B.build(conn, 6, ['flow'])
    assert {t: rows(conn, SCHEMA, t, ids) for t in COLUMNS} == others


def test_a_level_other_than_6_or_8_is_refused_before_anything_is_touched():
    with pytest.raises(ValueError):    # Level 8 is built since whgm WO-07
        B.build(None, 7)
