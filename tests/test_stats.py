
def test_empty_stats(client):
    response = client.get("/api/stats")

    assert response.status_code == 200

    assert response.json() == {
        "total": 0,
        "planned": 0,
        "playing": 0,
        "completed": 0,
        "average_progress": 0.0,
        "average_rating": None,
        "completion_rate": 0.0,
    }


def test_collection_stats(client, create_game):
    create_game(
        title="Cyberpunk 2077",
        progress=75,
        rating=9,
    )

    create_game(
        title="Red Dead Redemption 2",
        status="completed",
        rating=10,
    )

    create_game(
        title="Elden Ring",
        progress=35,
        rating=8,
    )

    create_game(
        title="Hogwarts Legacy",
    )

    response = client.get("/api/stats")

    assert response.status_code == 200

    assert response.json() == {
        "total": 4,
        "planned": 1,
        "playing": 2,
        "completed": 1,
        "average_progress": 52.5,
        "average_rating": 9.0,
        "completion_rate": 25.0,
    }


def test_stats_without_ratings(client, create_game):
    create_game(progress=50)

    response = client.get("/api/stats")

    assert response.status_code == 200

    stats = response.json()

    assert stats["total"] == 1
    assert stats["average_rating"] is None
    assert stats["average_progress"] == 50.0


def test_stats_after_delete(client, create_game):
    game = create_game(
        status="completed",
        rating=10,
    )

    response = client.delete(
        f"/api/games/{game['id']}"
    )

    assert response.status_code == 204

    stats = client.get("/api/stats").json()

    assert stats["total"] == 0
    assert stats["completed"] == 0
    assert stats["average_rating"] is None


def test_stats_after_update(client, create_game):
    game = create_game(progress=50)

    response = client.patch(
        f"/api/games/{game['id']}",
        json={"progress": 100},
    )

    assert response.status_code == 200

    stats = client.get("/api/stats").json()

    assert stats["playing"] == 0
    assert stats["completed"] == 1
    assert stats["average_progress"] == 100.0
    assert stats["completion_rate"] == 100.0
