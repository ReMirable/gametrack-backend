
import pytest

from fastapi.testclient import TestClient

from app.main import app


def test_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_empty_collection(client):
    response = client.get("/api/games")

    assert response.status_code == 200
    assert response.json() == []


def test_create_game(client):
    response = client.post(
        "/api/games",
        json={
            "title": "Cyberpunk 2077",
            "genre": "RPG",
            "platform": "PC",
        },
    )

    assert response.status_code == 201

    game = response.json()

    assert game["id"] > 0
    assert game["title"] == "Cyberpunk 2077"
    assert game["status"] == "planned"
    assert game["progress"] == 0
    assert game["rating"] is None
    assert game["created_at"]


def test_get_game(client, create_game):
    game = create_game()

    response = client.get(
        f"/api/games/{game['id']}"
    )

    assert response.status_code == 200
    assert response.json() == game


def test_update_game(client, create_game):
    game = create_game()

    response = client.patch(
        f"/api/games/{game['id']}",
        json={
            "title": "Cyberpunk 2077 Ultimate",
            "rating": 9,
            "notes": "Updated notes",
        },
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["title"] == "Cyberpunk 2077 Ultimate"
    assert updated["rating"] == 9
    assert updated["notes"] == "Updated notes"
    assert updated["platform"] == "PC"
    assert updated["created_at"] == game["created_at"]


def test_clear_optional_fields(client, create_game):
    game = create_game(
        rating=9,
        cover_url="https://example.com/cover.jpg",
    )

    response = client.patch(
        f"/api/games/{game['id']}",
        json={
            "rating": None,
            "cover_url": None,
        },
    )

    assert response.status_code == 200
    assert response.json()["rating"] is None
    assert response.json()["cover_url"] is None


def test_delete_game(client, create_game):
    game = create_game()

    response = client.delete(
        f"/api/games/{game['id']}"
    )

    assert response.status_code == 204
    assert response.content == b""

    response = client.get(
        f"/api/games/{game['id']}"
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "method",
    ["get", "patch", "delete"],
)
def test_game_not_found(client, method):
    url = "/api/games/99999"

    if method == "patch":
        response = client.patch(
            url,
            json={"rating": 8},
        )
    else:
        response = getattr(client, method)(url)

    assert response.status_code == 404


@pytest.mark.parametrize(
    "params, expected",
    [
        ({"search": "CYBERPUNK"}, ["Cyberpunk 2077"]),
        ({"status": "playing"}, ["Cyberpunk 2077"]),
        ({"platform": "pc"}, ["Cyberpunk 2077", "RDR 2"]),
        ({"genre": "rpg"}, ["Cyberpunk 2077", "Elden Ring"]),
        (
            {"platform": "PC", "status": "playing"},
            ["Cyberpunk 2077"],
        ),
        ({"search": "Unknown"}, []),
    ],
)
def test_filters(
    client,
    create_game,
    params,
    expected,
):
    create_game(
        title="Cyberpunk 2077",
        status="playing",
        progress=75,
    )

    create_game(
        title="RDR 2",
        genre="Action",
        status="completed",
        progress=100,
    )

    create_game(
        title="Elden Ring",
        platform="PS5",
    )

    response = client.get(
        "/api/games",
        params=params,
    )

    assert response.status_code == 200

    titles = [
        game["title"]
        for game in response.json()
    ]

    assert sorted(titles) == sorted(expected)


def test_unicode_search(client, create_game):
    create_game(title="Ведьмак 3")

    response = client.get(
        "/api/games",
        params={"search": "ВЕДЬМАК"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Ведьмак 3"


def test_database_persistence(db_path):
    with TestClient(app) as first_client:
        response = first_client.post(
            "/api/games",
            json={
                "title": "Test Game",
                "genre": "RPG",
                "platform": "PC",
            },
        )

        assert response.status_code == 201
        game_id = response.json()["id"]

    with TestClient(app) as second_client:
        response = second_client.get(
            f"/api/games/{game_id}"
        )

        assert response.status_code == 200
        assert response.json()["title"] == "Test Game"
