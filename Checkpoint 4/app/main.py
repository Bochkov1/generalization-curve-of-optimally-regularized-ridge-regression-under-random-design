from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.routers import auth, experiments, info, models
from app.services.seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    if settings.seed_on_startup:
        seed_if_empty()
    yield


app = FastAPI(
    title="Ridge monotonicity experiments",
    description="To run or delete experiments, get a token at POST /auth/token and press Authorize.",
    lifespan=lifespan,
)
app.include_router(info.router)
app.include_router(auth.router)
app.include_router(experiments.router)
app.include_router(models.router)
