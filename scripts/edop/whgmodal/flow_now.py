"""whgm WO-01, item 2c: each neighbour's flow class, at request time, instead of the saved q2_flow_pairs.csv.

The rule is WO-03's (notebooks/edop/whg/wo03_q2_flow.ipynb, cell 6, the `flow_real` column the generator reads): follow
next_down from the core and from the neighbour, stopping at a virtual link (a sink, endo = 2, whose next_down is set: a
topological link, not surface flow). The neighbour is dn1/dnN if it is on the core's chain (one step, or more), up1/upN if
the core is on its chain, otherwise same (both chains end at the same basin) or other. The Level 06 topology (16,397 rows)
is read once and kept in memory. Checked against the saved table: whgm_wo01_flow_compare.py.
"""
from scripts.edop.whg import level as L
_TOPO = {}
LIMIT = 5000


def topology(conn):
    """{hybas_id: (next_down, endo)} for every basin of the current level, read once per level."""
    n = L.get()
    if n not in _TOPO:
        _TOPO[n] = {int(h): (int(d), int(e)) for h, d, e in
                    conn.execute(L.q('SELECT hybas_id, next_down, endo FROM public.basin06')).fetchall()}
    return _TOPO[n]


def _chain(h, topo):
    """The basins below h along next_down, real links only: [(basin, steps)]."""
    out, seen = [], set()
    while len(out) < LIMIT:
        nd, endo = topo.get(h, (0, 0))
        if nd == 0 or nd in seen or (endo == 2 and nd > 0):
            break
        out.append(nd)
        seen.add(nd)
        h = nd
    return out


def classify(core, nb, topo):
    cc, nc = _chain(core, topo), _chain(nb, topo)
    if nb in cc:
        return 'dn1' if cc.index(nb) == 0 else 'dnN'
    if core in nc:
        return 'up1' if nc.index(core) == 0 else 'upN'
    return 'same' if (cc[-1] if cc else core) == (nc[-1] if nc else nb) else 'other'


def flow(conn, core, nb_ids):
    """{neighbour: class} for one core."""
    topo = topology(conn)
    return {int(n): classify(int(core), int(n), topo) for n in nb_ids}
