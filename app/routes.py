
from fastapi import (
    APIRouter,
    HTTPException,
    Response,
    status,
)

from app import services
from app.schemas import (
    GameCreate,
    GameUpdate,
    GameResponse,
    GameStatus,
    StatsResponse,
)


router = APIRouter()


@router.post(
    "/api/games",
    tags=["Games"],
    response_model=GameResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_game(game: GameCreate):
    """Добавить новую игру в коллекцию."""

    try:
        return services.create_game(game)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error


@router.get(
    "/api/games",
    tags=["Games"],
    response_model=list[GameResponse],
)
def get_games(
    search: str | None = None,
    status: GameStatus | None = None,
    platform: str | None = None,
    genre: str | None = None,
):
    """Получить список игр с поиском и фильтрацией."""

    return services.get_games(
        search=search,
        status=status,
        platform=platform,
        genre=genre,
    )


@router.get(
    "/api/games/{game_id}",
    tags=["Games"],
    response_model=GameResponse,
)
def get_game(game_id: int):
    """Получить игру по идентификатору."""

    game = services.get_game(game_id)

    if game is None:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        )

    return game


@router.patch(
    "/api/games/{game_id}",
    tags=["Games"],
    response_model=GameResponse,
)
def update_game(game_id: int, game: GameUpdate):
    """Изменить информацию об игре."""

    try:
        result = services.update_game(game_id, game)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        )

    return result


@router.delete(
    "/api/games/{game_id}",
    tags=["Games"],
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_game(game_id: int):
    """Удалить игру из коллекции."""

    deleted = services.delete_game(game_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


@router.get(
    "/api/stats",
    tags=["Statistics"],
    response_model=StatsResponse,
)
def get_stats():
    """Получить статистику игровой коллекции."""

    return services.get_stats()
