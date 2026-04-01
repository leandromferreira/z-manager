"""Endpoints de gerenciamento do servidor PZ."""

import logging

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/server", tags=["server"])


class CommandRequest(BaseModel):
    command: str


class CommandResponse(BaseModel):
    command: str
    executed: bool
    result: str | None = None
    error: str | None = None


class RestartRequest(BaseModel):
    reason: str | None = None
    graceful: bool = True


class WipeRequest(BaseModel):
    password: str
    description: str | None = None


class NewSeasonRequest(BaseModel):
    name: str
    description: str | None = None


@router.post("/command", response_model=CommandResponse)
async def execute_command(body: CommandRequest, request: Request):
    server = getattr(request.app.state, "server_service", None)
    if server is None:
        raise HTTPException(503, "Serviço não inicializado")
    try:
        r = await server.execute_command(body.command)
        return CommandResponse(
            command=r.command,
            executed=r.executed,
            result=r.result,
            error=r.error,
        )
    except Exception as e:
        log.exception("Erro ao executar comando")
        raise HTTPException(500, str(e)) from e


@router.post("/command/text", response_model=CommandResponse)
async def execute_command_text(command: str, request: Request):
    server = getattr(request.app.state, "server_service", None)
    if server is None:
        raise HTTPException(503, "Serviço não inicializado")
    try:
        r = await server.execute_command(command)
        return CommandResponse(
            command=r.command,
            executed=r.executed,
            result=r.result,
            error=r.error,
        )
    except Exception as e:
        log.exception("Erro ao executar comando")
        raise HTTPException(500, str(e)) from e


@router.post("/restart")
async def restart_server(body: RestartRequest, request: Request):
    restart = getattr(request.app.state, "restart_service", None)
    if restart is None:
        raise HTTPException(503, "Serviço não inicializado")
    if body.graceful:
        ok = await restart.graceful_restart(
            reason=body.reason or "reinício manual"
        )
    else:
        ok = await restart.restart_now(reason=body.reason)
    return {"success": ok, "graceful": body.graceful}


@router.post("/wipe")
async def wipe_server(body: WipeRequest, request: Request):
    from zmanager import config

    if not config.WIPE_PASSWORD or body.password != config.WIPE_PASSWORD:
        raise HTTPException(403, "Senha de wipe incorreta")
    server = getattr(request.app.state, "server_service", None)
    if server is None:
        raise HTTPException(503, "Serviço não inicializado")
    try:
        r = await server.execute_command("quit")
        log.warning("Wipe solicitado: %s", body.description)
        return {
            "success": r.executed,
            "message": "Servidor encerrado para wipe",
        }
    except Exception as e:
        raise HTTPException(500, str(e)) from e


@router.get("/status")
async def server_status(request: Request):
    server = getattr(request.app.state, "server_service", None)
    if server is None:
        raise HTTPException(503, "Serviço não inicializado")
    s = await server.get_status()
    return {
        "is_running": s.is_running,
        "pid": s.pid,
        "uptime": s.uptime,
    }


@router.post("/new-season")
async def new_season(body: NewSeasonRequest):
    from zmanager.app.application.services.season_service import (
        SeasonService,
    )
    svc = SeasonService()
    info = svc.new_season(body.name, body.description)
    return {
        "id": info.id,
        "name": info.name,
        "is_active": info.is_active,
        "start_date": info.start_date.isoformat(),
    }
