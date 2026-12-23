"""Health check: is the API running, and can it reach Qdrant?"""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from qdrant_client import AsyncQdrantClient

from app.config import Settings, get_settings

router = APIRouter()


class Health(BaseModel):
    api: Literal["ok"] = "ok"
    qdrant: Literal["ok", "unreachable"]


async def qdrant_is_up(settings: Annotated[Settings, Depends(get_settings)]) -> bool:
    client = AsyncQdrantClient(
        url=settings.qdrant_url,
        timeout=settings.qdrant_timeout_seconds,
        check_compatibility=False,
    )
    try:
        await client.get_collections()
    except Exception:  # any failure means the same thing here: Qdrant is not usable
        return False
    finally:
        await client.close()
    return True


@router.get("/health")
async def health(qdrant_up: Annotated[bool, Depends(qdrant_is_up)]) -> Health:
    return Health(qdrant="ok" if qdrant_up else "unreachable")
