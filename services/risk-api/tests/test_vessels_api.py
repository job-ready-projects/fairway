from fastapi.testclient import TestClient

from tests.conftest import VESSEL


def test_healthz(client: TestClient) -> None:
    assert client.get("/healthz").json() == {"status": "ok"}


def test_create_vessel_normalises_flag(vessel: dict[str, object]) -> None:
    assert vessel == {**VESSEL, "flag": "NO"}


def test_create_vessel_rejects_bad_check_digit(client: TestClient) -> None:
    response = client.post("/vessels", json={**VESSEL, "imo": 9074728})
    assert response.status_code == 422


def test_create_vessel_twice_conflicts(client: TestClient, vessel: dict[str, object]) -> None:
    assert client.post("/vessels", json=VESSEL).status_code == 409


def test_read_unknown_vessel_is_404(client: TestClient) -> None:
    assert client.get("/vessels/9321483").status_code == 404


def test_list_vessels_filters_by_flag(client: TestClient, vessel: dict[str, object]) -> None:
    client.post(
        "/vessels", json={"imo": 9321483, "name": "Moroni Star", "flag": "KM", "built_year": 1998}
    )
    assert [v["imo"] for v in client.get("/vessels").json()] == [9074729, 9321483]
    assert [v["imo"] for v in client.get("/vessels", params={"flag": "km"}).json()] == [9321483]


def test_port_call_departure_before_arrival_is_rejected(
    client: TestClient, vessel: dict[str, object]
) -> None:
    response = client.post(
        "/vessels/9074729/port-calls",
        json={"port": "NLRTM", "arrived_on": "2026-05-02", "departed_on": "2026-05-01"},
    )
    assert response.status_code == 422


def test_add_detention_to_unknown_vessel_is_404(client: TestClient) -> None:
    response = client.post(
        "/vessels/9321483/detentions",
        json={"detained_on": "2026-01-01", "port": "NLRTM", "reason": "fire safety"},
    )
    assert response.status_code == 404
