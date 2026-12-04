
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routes import router as games_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="GameTrack API",
    description=(
        "REST API для управления коллекцией видеоигр "
        "и отслеживания прогресса прохождения."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://remirable.github.io",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["System"])
def root():
    return {
        "name": "GameTrack API",
        "version": "1.0.0",
        "documentation": "/docs",
    }


@app.get("/api/health", tags=["System"])
def health_check():
    return {"status": "ok"}


app.include_router(games_router)
