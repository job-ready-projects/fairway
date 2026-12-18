import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.pool import StaticPool

from risk_api.db import Base
from risk_api.main import create_app

# Set to a Postgres URL to run the suite against Postgres (CI does). See docs/adr/0001.
TEST_DATABASE_URL = os.environ.get("FAIRWAY_TEST_DATABASE_URL")


def _make_engine() -> Engine:
    if TEST_DATABASE_URL:
        return create_engine(TEST_DATABASE_URL)
    return create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A fresh, empty database per test."""
    engine = _make_engine()
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(create_app(engine)) as test_client:
        yield test_client
    Base.metadata.drop_all(engine)
    engine.dispose()


VESSEL = {"imo": 9074729, "name": "Nordic Tern", "flag": "no", "built_year": 2024}


@pytest.fixture
def vessel(client: TestClient) -> dict[str, object]:
    response = client.post("/vessels", json=VESSEL)
    assert response.status_code == 201
    body: dict[str, object] = response.json()
    return body
