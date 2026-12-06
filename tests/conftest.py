import pytest

import app as payfast


@pytest.fixture
def client():
    payfast.app.config["TESTING"] = True
    with payfast.app.test_client() as c:
        yield c
