from fastapi.testclient import TestClient

EXPERIMENT = {"name": "small ridge", "method": "ridge_cv", "sample_sizes": [10, 40], "repetitions": 5}


def test_info(client: TestClient) -> None:
    assert client.get("/info").status_code == 200


def test_no_token_gives_401(client: TestClient) -> None:
    assert client.post("/experiments", json=EXPERIMENT).status_code == 401


def test_viewer_gives_403(client: TestClient, viewer_headers: dict[str, str]) -> None:
    assert client.post("/experiments", json=EXPERIMENT, headers=viewer_headers).status_code == 403


def test_wrong_method_gives_422(client: TestClient, admin_headers: dict[str, str]) -> None:
    bad = dict(EXPERIMENT, method="random_forest")
    assert client.post("/experiments", json=bad, headers=admin_headers).status_code == 422


def test_main_scenario(client: TestClient, admin_headers: dict[str, str]) -> None:
    response = client.post("/experiments", json=EXPERIMENT, headers=admin_headers)
    assert response.status_code == 201
    url = "/experiments/" + str(response.json()["id"])
    metrics = client.get(url + "/metrics").json()["metrics"]
    assert [m["sample_size"] for m in metrics] == [10, 40]
    assert client.delete(url, headers=admin_headers).status_code == 204
    assert client.get(url).status_code == 404
