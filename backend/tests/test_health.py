import pytest
from fastapi.testclient import TestClient

from app.api.health import qdrant_is_up
from app.config import Settings, get_settings
from app.main import app


@pytest.mark.parametrize(("up", "expected"), [(True, "ok"), (False, "unreachable")])
def test_health_reports_qdrant_state(up: bool, expected: str) -> None:
    app.dependency_overrides[qdrant_is_up] = lambda: up
    try:
        response = TestClient(app).get("/health")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json() == {"api": "ok", "qdrant": expected}


def test_health_does_not_crash_when_qdrant_is_down() -> None:
    dead = Settings(qdrant_url="http://127.0.0.1:1", qdrant_timeout_seconds=1)
    app.dependency_overrides[get_settings] = lambda: dead
    try:
        response = TestClient(app).get("/health")
    finally:
        app.dependency_overrides.clear()
    assert response.json()["qdrant"] == "unreachable"
