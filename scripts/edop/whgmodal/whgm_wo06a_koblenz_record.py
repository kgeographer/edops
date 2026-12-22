"""whgm WO-06a item 4: Koblenz as a locus exemplar among the stored sample profiles (the WHG tab of Using EDOPS).

Builds the record as POST /api/profile builds its profile: the medoid of the WO-05 fixture's Koblenz points, the several-points
switch on (S8 says "the most central of the points given"), and the locus sentence added at the end of Surroundings (text, runs,
template lines), its unit and note. Writes app/static/profiles/koblenz.json and response/koblenz.json in the samples' shapes
(the response file also carries the `locus` block), and adds Koblenz to index.json after the other places, keeping them.
Rebuild it whenever the templates change, as the other samples are rebuilt.

Usage: python -m scripts.edop.whgmodal.whgm_wo06a_koblenz_record
"""
import json
from pathlib import Path

from scripts.edop.whg import locus, profile_request, wo04_fill as W, wo10_profiles as P
from scripts.shared.db_utils import db_connect

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / 'docs/edop/_v1/whgmodal/whgm_wo05_loci_fixture.json'
NAME = 'Koblenz'
RECORD_ONLY = ('elev_source', 'rivers_timed_out', 'store_fallback', 'store_built')   # build_profile's extras, not in the samples


def build(level=6):
    members = next(l for l in json.loads(FIXTURE.read_text())['loci'] if l['key'] == 'koblenz')['members']
    sel = locus.select([[m['lon'], m['lat']] for m in members])
    lon, lat = sel['medoid']
    conn = db_connect()
    try:
        with W.locus_points(sel['distinct'] > 1):
            rec, _ = profile_request.build_profile(conn, lat, lon, level, NAME)
        others = locus.other_basins(conn, sel, rec['hybas_id'], level)
    finally:
        conn.close()
    for k in RECORD_ONLY:
        rec.pop(k, None)
    text, unit, tpl, note = locus.explained(NAME, others)
    s6 = next(s for s in rec['sections'] if s['id'] == 'S6')
    s6['filled'] = f"{s6['filled']} {text}"
    s6['runs'] = s6['runs'] + [dict(t=' ' + text)]
    s6['template'] = s6['template'] + [dict(type='text', text=' ')] + tpl
    rec['units']['S6.locus'] = dict(unit, scope='basin')      # stored records use point and basin; the route adds neighbours
    rec['notes'] = rec['notes'] + [note]
    rec['locus'] = dict(points_received=sel['received'], points_distinct=sel['distinct'],
                        medoid=dict(lon=lon, lat=lat, hybas_id=rec['hybas_id']),
                        points_used=sel['used'], points_set_aside=sel['set_aside'], other_basins=others)
    return rec


def main():
    rec = build()
    d = P.PROFILES_DIR
    (d / f"{rec['slug']}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1) + '\n')
    (d / 'response' / f"{rec['slug']}.json").write_text(
        json.dumps(dict(P.to_response(rec), locus=rec['locus']), ensure_ascii=False, indent=1) + '\n')
    index = [p for p in json.loads((d / 'index.json').read_text()) if p['slug'] != rec['slug']]
    index.append(dict(place=rec['place'], slug=rec['slug'], no_basin=False))
    (d / 'index.json').write_text(json.dumps(index, ensure_ascii=False, indent=1) + '\n')
    s6 = next(s for s in rec['sections'] if s['id'] == 'S6')['filled']
    s8 = next(s for s in rec['sections'] if s['id'] == 'S8')['filled']
    print(f"wrote {rec['slug']}.json (v{rec['template_version']}, basin {rec['hybas_id']}); index has {len(index)} places\nS6: {s6}\nS8: {s8}")


if __name__ == '__main__':
    main()
