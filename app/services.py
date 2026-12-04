
from datetime import datetime, timezone

from app.database import get_connection
from app.schemas import GameCreate, GameUpdate, GameStatus


def normalize_game_state(
    game: GameCreate | GameUpdate,
    current=None,
):
    fields = game.model_fields_set

    status = GameStatus(
        current["status"] if current else "planned"
    )
    progress = current["progress"] if current else 0

    if "status" in fields:
        status = game.status

    if "progress" in fields:
        progress = game.progress

    if "status" in fields and "progress" in fields:
        if status == GameStatus.PLANNED and progress != 0:
            raise ValueError(
                "Planned game must have 0% progress"
            )

        if status == GameStatus.COMPLETED and progress != 100:
            raise ValueError(
                "Completed game must have 100% progress"
            )

        if status == GameStatus.PLAYING and progress == 100:
            raise ValueError(
                "Playing game cannot have 100% progress"
            )

    elif "status" in fields:
        if status == GameStatus.COMPLETED:
            progress = 100

        elif status == GameStatus.PLANNED:
            progress = 0

        elif progress == 100:
            progress = 0

    elif "progress" in fields:
        if progress == 100:
            status = GameStatus.COMPLETED

        elif progress > 0:
            status = GameStatus.PLAYING

        else:
            status = GameStatus.PLANNED

    return status.value, progress


def create_game(game: GameCreate):
    status, progress = normalize_game_state(game)

    data = game.model_dump(mode="json")
    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO games (
                title, genre, platform, status,
                progress, rating, cover_url,
                notes, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["title"],
                data["genre"],
                data["platform"],
                status,
                progress,
                data["rating"],
                data["cover_url"],
                data["notes"],
                created_at,
            ),
        )

        row = connection.execute(
            "SELECT * FROM games WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        return dict(row)


def get_games(
    search=None,
    status=None,
    platform=None,
    genre=None,
):
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM games ORDER BY id DESC"
        ).fetchall()

        games = [dict(row) for row in rows]

    if search:
        query = search.strip().casefold()

        games = [
            game for game in games
            if query in game["title"].casefold()
        ]

    if status:
        games = [
            game for game in games
            if game["status"] == status
        ]

    if platform:
        games = [
            game for game in games
            if game["platform"].casefold()
            == platform.strip().casefold()
        ]

    if genre:
        games = [
            game for game in games
            if game["genre"].casefold()
            == genre.strip().casefold()
        ]

    return games


def get_game(game_id: int):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM games WHERE id = ?",
            (game_id,),
        ).fetchone()

        return dict(row) if row else None


def update_game(game_id: int, game: GameUpdate):
    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        row = connection.execute(
            "SELECT * FROM games WHERE id = ?",
            (game_id,),
        ).fetchone()

        if row is None:
            return None

        current = dict(row)

        status, progress = normalize_game_state(
            game, current
        )

        updates = game.model_dump(
            exclude_unset=True,
            mode="json",
        )

        current.update(updates)

        current["status"] = status
        current["progress"] = progress

        connection.execute(
            """
            UPDATE games
            SET title = ?,
                genre = ?,
                platform = ?,
                status = ?,
                progress = ?,
                rating = ?,
                cover_url = ?,
                notes = ?
            WHERE id = ?
            """,
            (
                current["title"],
                current["genre"],
                current["platform"],
                current["status"],
                current["progress"],
                current["rating"],
                current["cover_url"],
                current["notes"],
                game_id,
            ),
        )

        row = connection.execute(
            "SELECT * FROM games WHERE id = ?",
            (game_id,),
        ).fetchone()

        return dict(row)


def delete_game(game_id: int):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM games WHERE id = ?",
            (game_id,),
        )

        return cursor.rowcount > 0


def get_stats():
    games = get_games()

    total = len(games)

    planned = sum(
        game["status"] == "planned"
        for game in games
    )

    playing = sum(
        game["status"] == "playing"
        for game in games
    )

    completed = sum(
        game["status"] == "completed"
        for game in games
    )

    ratings = [
        game["rating"]
        for game in games
        if game["rating"] is not None
    ]

    average_progress = (
        round(
            sum(game["progress"] for game in games)
            / total,
            2,
        )
        if total else 0.0
    )

    average_rating = (
        round(sum(ratings) / len(ratings), 2)
        if ratings else None
    )

    completion_rate = (
        round(completed / total * 100, 2)
        if total else 0.0
    )

    return {
        "total": total,
        "planned": planned,
        "playing": playing,
        "completed": completed,
        "average_progress": average_progress,
        "average_rating": average_rating,
        "completion_rate": completion_rate,
    }
