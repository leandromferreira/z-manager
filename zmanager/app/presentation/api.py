"""Rotas FastAPI do gerenciador do servidor."""

import logging
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from zmanager.app.application.services.monitor_service import MonitorService
from zmanager.app.application.services.server_service import ServerService

log = logging.getLogger(__name__)

app = FastAPI(
    title="Project Zomboid Server Manager",
    description="API para gerenciamento do servidor Project Zomboid",
    version="0.1.0",
)


# --- Schemas (request/response) ---

class CommandRequest(BaseModel):
    command: str


class CommandResponse(BaseModel):
    command: str
    executed: bool
    result: str | None = None
    error: str | None = None


class StatusResponse(BaseModel):
    is_running: bool
    pid: int | None = None
    uptime: float | None = None


# --- Dependencies: serviços vêm do app.state (definido no main) ---

@app.get("/")
def root():
    return {"name": "Project Zomboid Server Manager", "version": "0.1.0", "status": "running"}


@app.get("/health")
async def health():
    server = getattr(app.state, "server_service", None)
    if server is None:
        raise HTTPException(503, "Serviço não inicializado")
    try:
        status = await server.get_status()
        return {
            "status": "healthy" if status.is_running else "unhealthy",
            "server_running": status.is_running,
        }
    except Exception as e:
        log.exception("Health check: %s", e)
        raise HTTPException(503, f"Erro ao verificar saúde: {e}") from e


@app.post("/api/server/command", response_model=CommandResponse)
async def execute_command_json(body: CommandRequest):
    server = getattr(app.state, "server_service", None)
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
        log.exception("Comando: %s", e)
        raise HTTPException(500, f"Erro ao executar comando: {e}") from e


@app.post("/api/server/command/text", response_model=CommandResponse)
async def execute_command_text(
    command: Annotated[str, Query(description="Comando a ser executado")],
):
    server = getattr(app.state, "server_service", None)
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
        log.exception("Comando: %s", e)
        raise HTTPException(500, f"Erro ao executar comando: {e}") from e


@app.get("/api/server/status", response_model=StatusResponse)
async def get_server_status():
    server = getattr(app.state, "server_service", None)
    if server is None:
        raise HTTPException(503, "Serviço não inicializado")
    try:
        s = await server.get_status()
        return StatusResponse(
            is_running=s.is_running,
            pid=s.pid,
            uptime=s.uptime,
        )
    except Exception as e:
        log.exception("Status: %s", e)
        raise HTTPException(500, f"Erro ao obter status: {e}") from e


@app.post("/api/server/message")
async def send_message(
    message: Annotated[str, Query(description="Mensagem a ser enviada")],
):
    server = getattr(app.state, "server_service", None)
    if server is None:
        raise HTTPException(503, "Serviço não inicializado")
    try:
        ok = await server.send_message(message)
        return {"success": ok, "message": message}
    except Exception as e:
        log.exception("Mensagem: %s", e)
        raise HTTPException(500, f"Erro ao enviar mensagem: {e}") from e


@app.on_event("startup")
async def startup():
    log.info("API iniciada")
    monitor = getattr(app.state, "monitor_service", None)
    if monitor:
        await monitor.start()


@app.on_event("shutdown")
async def shutdown():
    monitor = getattr(app.state, "monitor_service", None)
    if monitor:
        await monitor.stop()
    log.info("API encerrada")
