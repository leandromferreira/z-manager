"""Endpoints administrativos: jogadores, temporadas e saúde."""

import logging

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["admin"])


class BanRequest(BaseModel):
    steam_id: str
    reason: str | None = None


class UnbanRequest(BaseModel):
    steam_id: str


@router.get("/players")
async def list_players():
    """Lista todos os jogadores cadastrados."""
    from zmanager.app.application.services.player_service import PlayerService
    svc = PlayerService()
    return svc.list_players()


@router.post("/players/ban")
async def ban_player(body: BanRequest):
    """Bane um jogador pelo Steam ID."""
    from zmanager.app.application.services.player_service import PlayerService
    svc = PlayerService()
    result = svc.ban_player(body.steam_id, body.reason)
    if not result:
        raise HTTPException(404, f"Jogador não encontrado: {body.steam_id}")
    return result


@router.post("/players/unban")
async def unban_player(body: UnbanRequest):
    """Remove o banimento de um jogador."""
    from zmanager.app.application.services.player_service import PlayerService
    svc = PlayerService()
    result = svc.unban_player(body.steam_id)
    if not result:
        raise HTTPException(404, f"Jogador não encontrado: {body.steam_id}")
    return result


@router.get("/seasons")
async def list_seasons():
    """Lista todas as temporadas."""
    from zmanager.app.application.services.season_service import SeasonService
    svc = SeasonService()
    seasons = svc.list_all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "is_active": s.is_active,
            "start_date": s.start_date.isoformat(),
            "end_date": s.end_date.isoformat() if s.end_date else None,
            "description": s.description,
        }
        for s in seasons
    ]


@router.get("/seasons/current")
async def current_season():
    """Retorna a temporada ativa."""
    from zmanager.app.application.services.season_service import SeasonService
    svc = SeasonService()
    info = svc.get_current()
    if not info:
        raise HTTPException(404, "Nenhuma temporada ativa")
    return {
        "id": info.id,
        "name": info.name,
        "is_active": info.is_active,
        "start_date": info.start_date.isoformat(),
        "end_date": info.end_date.isoformat() if info.end_date else None,
        "description": info.description,
    }


@router.post("/seasons/end")
async def end_season():
    """Encerra a temporada ativa."""
    from zmanager.app.application.services.season_service import SeasonService
    svc = SeasonService()
    info = svc.end_current()
    if not info:
        raise HTTPException(404, "Nenhuma temporada ativa para encerrar")
    return {
        "id": info.id,
        "name": info.name,
        "is_active": info.is_active,
        "end_date": info.end_date.isoformat() if info.end_date else None,
    }


@router.post("/system/restart")
async def restart_app(request: Request):
    """Reinicia a aplicação gerenciadora via systemd."""
    restart = getattr(request.app.state, "restart_service", None)
    if restart is None:
        raise HTTPException(503, "Serviço não inicializado")
    ok = await restart.restart_app()
    return {"success": ok}
