"""whgm WO-08 item 5: rebuild the stored sample profiles (app/static/profiles/, the WHG tab of Using EDOPS) at the current templates,
at Level 6 (<slug>.json) and Level 8 (<slug>-l8.json, with `level: 8`).

The nine samples with a basin are built as GET /api/profile builds them, with their names; Tristan da Cunha (no basin) keeps
its record and has no Level 8 record. Koblenz is built by whgm_wo06a_koblenz_record, as POST builds it. Each record's response
file goes in response/. index.json lists the places (Level 6 slugs) and is left in order. Replaces the wo10_profiles notebook
as the way to rebuild the samples.

Usage: python -m scripts.edop.whgmodal.whgm_wo08_sample_records
"""
import json

from scripts.edop.whg import profile_request, wo10_profiles as P
from scripts.edop.whgmodal import whgm_wo06a_koblenz_record as K
from scripts.shared.db_utils import db_connect


def _write(rec, slug, extra=None):
    d = P.PROFILES_DIR
    (d / f'{slug}.json').write_text(json.dumps(rec, ensure_ascii=False, indent=1) + '\n')
    (d / 'response' / f'{slug}.json').write_text(json.dumps(dict(P.to_response(rec), **(extra or {})), ensure_ascii=False, indent=1) + '\n')


def main():
    d = P.PROFILES_DIR
    index = [p for p in json.loads((d / 'index.json').read_text()) if p['slug'] != 'koblenz']
    old = {p['slug']: json.loads((d / f"{p['slug']}.json").read_text()) for p in index}
    records = []
    conn = db_connect()
    try:
        for p in index:
            rec = old[p['slug']]
            if not rec['no_basin']:
                for level in (6, 8):
                    new, _ = profile_request.build_profile(conn, float(rec['lat']), float(rec['lon']), level, rec['place'])
                    for k in K.RECORD_ONLY:
                        new.pop(k, None)
                    new['slug'], new['lat'], new['lon'] = rec['slug'], rec['lat'], rec['lon']
                    if level == 8:
                        new['level'] = 8
                        _write(new, rec['slug'] + '-l8')
                    else:
                        l6 = new
                    print(f"{rec['slug']} L{level}: v{new['template_version']}, basin {new['hybas_id']}")
                rec = l6
            records.append(rec)
    finally:
        conn.close()
    P.write_records(records)
    K.main()
    k8 = K.build(8)
    k8['level'] = 8
    _write(k8, 'koblenz-l8', dict(locus=k8['locus']))
    print(f"koblenz L8: v{k8['template_version']}, basin {k8['hybas_id']}, other basins {[o['hybas_id'] for o in k8['locus']['other_basins']]}")


if __name__ == '__main__':
    main()
