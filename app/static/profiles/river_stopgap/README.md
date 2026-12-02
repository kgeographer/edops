# River stopgap

A stopgap, to be retired. `rivers.csv` holds the river rows (S3.1, S3.3) of the ten sample places and `labels.csv` the Wikidata
labels those rows name, copied by `scripts/edop/whgmodal/whgm_wo02_sample_rivers.py` from `output/edop/whg/`, which is not
tracked and is not on the server. They let the profile route give the sample places their river sentences, and the
OpenStreetMap credit (S8.osm), which the generator adds whenever a river name is shown. A place outside the ten has no row and
no river sentences.

Names still pass the generator's checks against `gaz.ne_rivers_10m` and `gaz.osm_river_lines` (database tables that must be on
the server). Delete this folder, `wo07_rivers.sample_table()` and the `labels()` fallback when a request-time river lookup is
wired in (WO-02 item 4).
