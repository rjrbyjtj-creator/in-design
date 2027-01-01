import logging
import os
import re
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from livekit import api

LIVEKIT_URL = os.getenv("LIVEKIT_URL", "").strip()
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY", "").strip()
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET", "").strip()
logger = logging.getLogger("replik-meet-api")
AGENT_NAMES = ("Laira", "Loki")
ALLOWED_ORIGINS = [v.strip() for v in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:5500").split(",") if v.strip()]

app = FastAPI(title="REPLIK Meet API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

class TokenRequest(BaseModel):
    room: str = Field(default="codex-ai-sync", min_length=3, max_length=64)
    identity: str = Field(min_length=2, max_length=64)
    display_name: Optional[str] = Field(default=None, max_length=80)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "replik-meet-api", "livekit_configured": bool(LIVEKIT_URL and LIVEKIT_API_KEY and LIVEKIT_API_SECRET)}

@app.get("/api/meet/config")
async def meet_config():
    return {"configured": bool(LIVEKIT_URL and LIVEKIT_API_KEY and LIVEKIT_API_SECRET), "room": "codex-ai-sync"}

async def dispatch_meeting_agents(room_name: str) -> list[str]:
    """Dispatch the two Agora workers once per room."""
    dispatched: list[str] = []
    try:
        async with api.LiveKitAPI() as lkapi:
            current = await lkapi.agent_dispatch.list_dispatch(room_name=room_name)
            existing = {item.agent_name.lower() for item in current}
            for agent_name in AGENT_NAMES:
                if agent_name.lower() in existing:
                    dispatched.append(agent_name)
                    continue
                await lkapi.agent_dispatch.create_dispatch(
                    api.CreateAgentDispatchRequest(agent_name=agent_name, room=room_name)
                )
                dispatched.append(agent_name)
    except Exception:
        logger.exception("Could not dispatch Agora agents to room %s", room_name)
    return dispatched


@app.post("/api/meet/token")
async def create_meeting_token(payload: TokenRequest):
    if not (LIVEKIT_URL and LIVEKIT_API_KEY and LIVEKIT_API_SECRET):
        raise HTTPException(status_code=503, detail="تنظیمات LiveKit در بک‌اند کامل نیست؛ LIVEKIT_URL، LIVEKIT_API_KEY و LIVEKIT_API_SECRET را تنظیم کن.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{3,64}", payload.room):
        raise HTTPException(status_code=400, detail="نام اتاق معتبر نیست.")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{2,64}", payload.identity):
        raise HTTPException(status_code=400, detail="شناسه کاربر معتبر نیست.")
    token = (
        api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET)
        .with_identity(payload.identity)
        .with_name(payload.display_name or payload.identity)
        .with_grants(api.VideoGrants(room_join=True, room=payload.room, can_publish=True, can_subscribe=True, can_publish_data=True))
        .to_jwt()
    )
    agents_dispatched = await dispatch_meeting_agents(payload.room)
    return {
        "url": LIVEKIT_URL,
        "token": token,
        "room": payload.room,
        "agents_requested": list(AGENT_NAMES),
        "agents_dispatched": agents_dispatched,
    }
