"""Aplicação FastAPI principal."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from zmanager.app.presentation.routers import (
    admin,
    logs,
    map_cleaner,
    server,
    zombie_kills,
)

log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("API iniciada")
    monitor = getattr(app.state, "monitor_service", None)
    if monitor:
        await monitor.start()

    scheduler = getattr(app.state, "scheduler", None)
    if scheduler:
        scheduler.start()
        log.info("Agendador de tarefas iniciado")

    yield

    if scheduler:
        scheduler.shutdown(wait=False)
    if monitor:
        await monitor.stop()
    log.info("API encerrada")


app = FastAPI(
    title="PZ Manager",
    description="API de gerenciamento do servidor Project Zomboid",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(server.router)
app.include_router(zombie_kills.router)
app.include_router(logs.router)
app.include_router(map_cleaner.router)
app.include_router(admin.router)


@app.get("/", tags=["health"])
def root():
    return {
        "name": "PZ Manager",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/health", tags=["health"])
async def health(request: Request):
    server_svc = getattr(request.app.state, "server_service", None)
    if server_svc is None:
        return {"status": "starting", "server_running": None}
    s = await server_svc.get_status()
    return {
        "status": "healthy" if s.is_running else "degraded",
        "server_running": s.is_running,
        "pid": s.pid,
        "uptime": s.uptime,
    }
