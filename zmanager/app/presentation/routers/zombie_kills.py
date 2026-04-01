"""Endpoints de rastreamento de kills de zumbis."""

import logging

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/zombie-kills", tags=["zombie-kills"])


class KillEntry(BaseModel):
    steamIdHigh: int = 0
    steamIdLow: int = 0
    username: str = ""
    characterName: str = ""
    zombieKills: int = 0
    survivalHours: float = 0.0
    x: float | None = None
    y: float | None = None
    z: float | None = None
    health: float | None = None
    isInfected: bool = False
    skills: dict = {}


@router.post("/consume")
async def consume_kills(entries: list[KillEntry]):
    """Recebe uma lista de snapshots de personagens com dados de kill."""
    from zmanager.app.application.services.zombie_kills_service import (
        ZombieKillsService,
    )
    svc = ZombieKillsService()
    result = svc.process_batch([e.model_dump() for e in entries])
    return result


@router.post("/consume/jsonl")
async def consume_kills_jsonl(request: Request):
    """Recebe dados de kills em formato JSONL (uma entrada JSON por linha)."""
    import json
    from zmanager.app.application.services.zombie_kills_service import (
        ZombieKillsService,
    )
    body = await request.body()
    entries = []
    for line in body.decode("utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError as e:
                log.warning("Linha JSONL inválida: %s — %s", line[:100], e)
    svc = ZombieKillsService()
    return svc.process_batch(entries)


@router.get("/leaderboard/kills")
async def leaderboard_kills(
    season_id: int | None = None, limit: int = 10
):
    """Top personagens por kills de zumbis."""
    from zmanager.app.application.services.season_service import SeasonService
    svc = SeasonService()
    entries = svc.leaderboard_kills(season_id=season_id, limit=limit)
    return [
        {
            "rank": e.rank,
            "steam_id": e.steam_id,
            "character_name": e.character_name,
            "zombie_kills": e.zombie_kills,
            "survival_hours": e.survival_hours,
        }
        for e in entries
    ]


@router.get("/leaderboard/hours")
async def leaderboard_hours(
    season_id: int | None = None, limit: int = 10
):
    """Top personagens por horas de sobrevivência."""
    from zmanager.app.application.services.season_service import SeasonService
    svc = SeasonService()
    entries = svc.leaderboard_hours(season_id=season_id, limit=limit)
    return [
        {
            "rank": e.rank,
            "steam_id": e.steam_id,
            "character_name": e.character_name,
            "zombie_kills": e.zombie_kills,
            "survival_hours": e.survival_hours,
        }
        for e in entries
    ]
