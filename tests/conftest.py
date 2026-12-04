
import pytest

from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test_gametrack.db"

    monkeypatch.setattr(
        database,
        "DB_PATH",
        path,
    )

    return path


@pytest.fixture
def client(db_path):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def create_game(client):
    def factory(**overrides):
        payload = {
            "title": "Cyberpunk 2077",
            "genre": "RPG",
            "platform": "PC",
        }

        payload.update(overrides)

        response = client.post(
            "/api/games",
            json=payload,
        )

        assert response.status_code == 201
        return response.json()

    return factory
