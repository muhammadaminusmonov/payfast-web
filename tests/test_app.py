"""Unit tests: no database needed."""
import pytest

import app as payfast


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_version_is_set():
    assert payfast.VERSION.count(".") == 2
