from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class GameStatus(str, Enum):
    PLANNED = "planned"
    PLAYING = "playing"
    COMPLETED = "completed"


class GameCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    title: str = Field(min_length=1, max_length=150)
    genre: str = Field(min_length=1, max_length=80)
    platform: str = Field(min_length=1, max_length=80)

    status: GameStatus = GameStatus.PLANNED

    progress: int = Field(
        default=0,
        ge=0,
        le=100,
        strict=True,
    )

    rating: int | None = Field(
        default=None,
        ge=1,
        le=10,
        strict=True,
    )

    cover_url: HttpUrl | None = None

    notes: str = Field(
        default="",
        max_length=2000,
    )


class GameResponse(GameCreate):
    id: int
    created_at: datetime

class GameUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    title: str | None = Field(
        default=None, min_length=1, max_length=150
    )
    genre: str | None = Field(
        default=None, min_length=1, max_length=80
    )
    platform: str | None = Field(
        default=None, min_length=1, max_length=80
    )
    status: GameStatus | None = None

    progress: int | None = Field(
        default=None, ge=0, le=100, strict=True
    )
    rating: int | None = Field(
        default=None, ge=1, le=10, strict=True
    )

    cover_url: HttpUrl | None = None

    notes: str | None = Field(
        default=None, max_length=2000
    )

    @model_validator(mode="after")
    def validate_update(self):
        required_fields = (
            "title", "genre", "platform",
            "status", "progress", "notes",
        )

        for field in required_fields:
            if (
                field in self.model_fields_set
                and getattr(self, field) is None
            ):
                raise ValueError(f"{field} cannot be null")

        return self


class StatsResponse(BaseModel):
    total: int
    planned: int
    playing: int
    completed: int
    average_progress: float
    average_rating: float | None
    completion_rate: float
