"""Application lifespan: startup/shutdown."""
from contextlib import asynccontextmanager
from typing import AsyncIterator

import redis.asyncio as redis
from fastapi import FastAPI

from src.core.config import get_settings
from src.infrastructure.db import dispose_engine
from src.infrastructure.scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()

    # Startup
    app.state.redis = await redis.from_url(settings.redis_url, decode_responses=True)
    start_scheduler()

    yield

    # Shutdown
    stop_scheduler()
    await app.state.redis.aclose()
    await dispose_engine()
