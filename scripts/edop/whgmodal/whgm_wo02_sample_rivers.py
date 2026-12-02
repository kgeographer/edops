"""whgm WO-02: the river rows of the ten sample places as tracked data (a stopgap).

The river sentences (S3.1, S3.3) and the OpenStreetMap credit (S8.osm) read a per-point table that exists only under output/
(gitignored), so a deployed route would lose them for the sample places. This copies the ten places' rows, and the Wikidata
labels those rows name, to app/static/profiles/river_stopgap/. Retire both files when a request-time river lookup is wired in
(WO-02 item 4); wo07_rivers.sample_table() and the labels() fallback go with them.

Usage: python -m scripts.edop.whgmodal.whgm_wo02_sample_rivers
"""
import pandas as pd

from scripts.edop.whg import wo03_common as C
from scripts.edop.whg import wo07_rivers as RV

OUT = C.ROOT / 'app' / 'static' / 'profiles' / 'river_stopgap'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    t = pd.read_csv(RV.RIVERS_CSV, low_memory=False).drop_duplicates('key', keep='last')
    keys = {RV.key(lat, lon) for lat, lon in C.PLACES.values()}
    rows = t[t['key'].isin(keys)]
    rows.to_csv(OUT / 'rivers.csv', index=False)
    qids = {q for c in rows.columns if c.endswith('qid') or c.endswith('qid2') for q in rows[c].dropna() if isinstance(q, str) and q}
    lab = pd.read_csv(RV.LABELS_CSV).fillna('')
    lab[lab['qid'].isin(qids)].to_csv(OUT / 'labels.csv', index=False)
    print(f'{len(rows)} river rows for {len(keys)} places; {len(qids)} Wikidata ids; labels written: {int(lab["qid"].isin(qids).sum())}')


if __name__ == '__main__':
    main()
