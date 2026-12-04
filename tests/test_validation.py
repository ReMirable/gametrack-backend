
import pytest


@pytest.mark.parametrize(
    "invalid_data",
    [
        {"title": ""},
        {"title": "   "},
        {"genre": ""},
        {"platform": ""},
        {"progress": -1},
        {"progress": 150},
        {"progress": "50"},
        {"rating": 0},
        {"rating": 11},
        {"status": "unknown"},
        {"cover_url": "not-a-url"},
        {"unknown_field": "value"},
    ],
)
def test_invalid_create(client, invalid_data):
    payload = {
        "title": "Test Game",
        "genre": "RPG",
        "platform": "PC",
    }

    payload.update(invalid_data)

    response = client.post(
        "/api/games",
        json=payload,
    )

    assert response.status_code == 422

    assert client.get("/api/games").json() == []


@pytest.mark.parametrize(
    "state",
    [
        {"status": "planned", "progress": 50},
        {"status": "completed", "progress": 80},
        {"status": "playing", "progress": 100},
    ],
)
def test_conflicting_create_state(client, state):
    payload = {
        "title": "Test Game",
        "genre": "RPG",
        "platform": "PC",
    }

    payload.update(state)

    response = client.post(
        "/api/games",
        json=payload,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "state, expected_status, expected_progress",
    [
        ({"progress": 50}, "playing", 50),
        ({"progress": 100}, "completed", 100),
        ({"status": "completed"}, "completed", 100),
        ({"status": "playing"}, "playing", 0),
    ],
)
def test_create_state_normalization(
    create_game,
    state,
    expected_status,
    expected_progress,
):
    game = create_game(**state)

    assert game["status"] == expected_status
    assert game["progress"] == expected_progress


@pytest.mark.parametrize(
    "initial, patch, expected_status, expected_progress",
    [
        (
            {},
            {"progress": 50},
            "playing",
            50,
        ),
        (
            {"progress": 50},
            {"progress": 100},
            "completed",
            100,
        ),
        (
            {"progress": 50},
            {"status": "completed"},
            "completed",
            100,
        ),
        (
            {"progress": 50},
            {"status": "planned"},
            "planned",
            0,
        ),
        (
            {"status": "completed"},
            {"status": "playing"},
            "playing",
            0,
        ),
        (
            {"progress": 50},
            {"progress": 0},
            "planned",
            0,
        ),
    ],
)
def test_update_state_normalization(
    client,
    create_game,
    initial,
    patch,
    expected_status,
    expected_progress,
):
    game = create_game(**initial)

    response = client.patch(
        f"/api/games/{game['id']}",
        json=patch,
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["status"] == expected_status
    assert updated["progress"] == expected_progress


@pytest.mark.parametrize(
    "invalid_data",
    [
        {"title": None},
        {"progress": None},
        {"rating": 15},
        {"progress": 101},
        {"status": "completed", "progress": 30},
    ],
)
def test_invalid_update(
    client,
    create_game,
    invalid_data,
):
    game = create_game()

    response = client.patch(
        f"/api/games/{game['id']}",
        json=invalid_data,
    )

    assert response.status_code == 422

    current = client.get(
        f"/api/games/{game['id']}"
    ).json()

    assert current == game
