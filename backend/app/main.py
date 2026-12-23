import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from qdrant_client import AsyncQdrantClient

from app.agents.system import build_system
from app.api.ask import router as ask_router
from app.api.health import router as health_router
from app.api.limits import VisitorLimit
from app.config import get_settings

# Only our own log. The HTTP library would print addresses, and an address can contain a key
logging.getLogger("app").setLevel(logging.INFO)
logging.getLogger("app").addHandler(logging.StreamHandler())


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.qdrant_url, timeout=settings.qdrant_timeout_seconds)
    app.state.settings = settings
    app.state.visitor_limit = VisitorLimit(settings.visitor_per_minute, settings.visitor_per_day)
    app.state.system = build_system(settings, client)  # loads the embedding model
    yield
    await client.close()


app = FastAPI(title="Agentic Knowledge System", lifespan=lifespan)
app.include_router(health_router)
app.include_router(ask_router)
# The PDFs are synthetic and public. facts.yaml lies in the same folder but is not a secret
app.mount(
    "/documents",
    StaticFiles(directory=get_settings().documents_dir, check_dir=False),
    name="documents",
)
