"""scope=basin returns the HydroBASINS id and each variable's unit (pueblo WO-01b, edops #9). Additions only."""

import pytest
from fastapi.testclient import TestClient

CLIFF_PALACE = {"scope": "basin", "lat": 37.16667, "lon": -108.47278, "bands": "ABCDE"}


@pytest.fixture(scope="module")
def client(db_available):
    if not db_available:
        pytest.skip("DB not available")
    from app.main import app
    with TestClient(app) as client:
        yield client


@pytest.mark.parametrize("level,row_id,hybas_id", [(8, 154681, 7080612800), (6, 13365, 7060607440)])
def test_hybas_id_beside_row_id(client, level, row_id, hybas_id):
    for flat in ("false", "true"):
        d = client.get("/api/signature", params={**CLIFF_PALACE, "level": level, "flat": flat}).json()
        assert d["id"] == row_id
        assert d["hybas_id"] == hybas_id and isinstance(d["hybas_id"], int)


def test_unit_on_every_band_item(client):
    d = client.get("/api/signature", params={**CLIFF_PALACE, "level": 8}).json()
    items = {i["key"]: i for b in d["signature_bands"].values() for i in b["items"]}
    assert all(set(i) == {"key", "label", "value", "unit"} for i in items.values())
    assert items["precip_yr"]["unit"] == "mm/yr"
    assert items["discharge_yr"]["unit"] == "m³/s"
    assert items["biome"]["unit"] is None


def test_flat_units_match_band_units(client):
    params = {**CLIFF_PALACE, "level": 8}
    nested = client.get("/api/signature", params=params).json()
    flat = client.get("/api/signature", params={**params, "flat": "true"}).json()
    expected = {i["key"]: i["unit"] for b in nested["signature_bands"].values() for i in b["items"] if i["unit"]}
    assert flat["units"] == expected
    assert all(k in flat for k in flat["units"])
