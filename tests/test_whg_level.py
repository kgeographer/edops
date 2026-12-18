"""whgm WO-07, item 2: the basin level passed through the generator, the store code and the build script."""
import pytest

from app.db.connection import db_connect
from scripts.edop.whg import level as L
from scripts.edop.whg import profile_request as PR
from scripts.edop.whgmodal import flow_now

TBILISI = (41.72, 44.79)


@pytest.fixture(scope='module')
def conn():
    c = db_connect()
    yield c
    c.close()


def test_level_6_is_the_default_and_its_sql_is_unchanged():
    sql = 'SELECT 1 FROM public.basin06 b JOIN public.v_basin06_persist_rev2 v USING (hybas_id)'
    assert L.get() == 6 and L.q(sql) == sql and L.table() == 'public.basin06'


def test_level_8_names_its_own_table_and_view_and_resets_afterwards():
    with L.at(8):
        assert L.q('FROM public.basin06, public.v_basin06_persist_rev2') == 'FROM public.basin08, public.v_basin08_persist_rev2'
    assert L.get() == 6


def test_only_levels_6_and_8():
    with pytest.raises(ValueError):
        with L.at(7):
            pass


def test_flow_topology_is_read_per_level(conn):
    n6, n8 = (conn.execute(f'SELECT count(*) FROM public.basin0{n}').fetchone()[0] for n in (6, 8))
    assert len(flow_now.topology(conn)) == n6
    with L.at(8):
        assert len(flow_now.topology(conn)) == n8
    assert len(flow_now.topology(conn)) == n6


def test_a_level_8_request_is_still_served_from_its_level_6_parent(conn):
    rec, _ = PR.build_profile(conn, *TBILISI, level=8, name='Tbilisi')
    assert conn.execute('SELECT 1 FROM public.basin06 WHERE hybas_id = %s', (rec['hybas_id'],)).fetchone()


def test_the_trial_profiles_the_level_8_basin_itself(conn):
    rec, _ = PR.build_profile(conn, *TBILISI, name='Tbilisi', profile_level=8)
    hid = rec['hybas_id']
    assert conn.execute('SELECT 1 FROM public.basin08 WHERE hybas_id = %s', (hid,)).fetchone()
    assert not conn.execute('SELECT 1 FROM public.basin06 WHERE hybas_id = %s', (hid,)).fetchone()
    assert rec['sections'] and L.get() == 6
