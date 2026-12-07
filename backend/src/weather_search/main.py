from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from weather_search.controllers import (
    comparison_controller,
    watchlist_controller,
    weather_controller,
)
from weather_search.repositories import init_schema


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Menyiapkan skema SQLite sebelum request pertama, bukan saat import."""
    init_schema()
    yield


app = FastAPI(title="Weather Search API", lifespan=lifespan)
app.include_router(watchlist_controller.router)
app.include_router(weather_controller.router)
app.include_router(comparison_controller.router)
