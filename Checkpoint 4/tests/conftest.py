import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

os.environ.update(
    DATABASE_URL="sqlite:///./test.db",
    JWT_SECRET="test-secret-with-at-least-32-bytes",
    ADMIN_USERNAME="admin",
    ADMIN_PASSWORD="admin-pass",
    VIEWER_USERNAME="viewer",
    VIEWER_PASSWORD="viewer-pass",
    SEED_ON_STARTUP="false",
)

from app.db import Base, engine
from app.main import app


@pytest.fixture()
def client() -> Iterator[TestClient]:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield TestClient(app)


def get_headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    response = client.post("/auth/token", json={"username": username, "password": password})
    return {"Authorization": "Bearer " + response.json()["access_token"]}


@pytest.fixture()
def admin_headers(client: TestClient) -> dict[str, str]:
    return get_headers(client, "admin", "admin-pass")


@pytest.fixture()
def viewer_headers(client: TestClient) -> dict[str, str]:
    return get_headers(client, "viewer", "viewer-pass")
