from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from risk_api.db import Base
from risk_api.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A fresh in-memory database per test. See docs/adr/0001."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with TestClient(create_app(engine)) as test_client:
        yield test_client
    engine.dispose()


VESSEL = {"imo": 9074729, "name": "Nordic Tern", "flag": "no", "built_year": 2024}


@pytest.fixture
def vessel(client: TestClient) -> dict[str, object]:
    response = client.post("/vessels", json=VESSEL)
    assert response.status_code == 201
    body: dict[str, object] = response.json()
    return body
