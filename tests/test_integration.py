"""Integration tests: they talk to a real PostgreSQL."""
import pytest

import app as payfast

pytestmark = pytest.mark.integration


def test_database_answers():
    with payfast.get_conn() as conn:
        assert conn.execute("SELECT 1").fetchone()[0] == 1


def test_payment_is_stored(client):
    resp = client.post("/payments", json={"amount": 150000})
    assert resp.status_code == 201
    new_id = resp.get_json()["id"]
    listed = client.get("/payments").get_json()
    assert any(p["id"] == new_id and p["amount"] == 150000 for p in listed)
