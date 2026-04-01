"""Endpoints de limpeza de arquivos de mapa."""

import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/map-cleaner", tags=["map-cleaner"])


class CleanRequest(BaseModel):
    dry_run: bool = True
    protected_coords: list[tuple[int, int]] = []


@router.get("/list")
async def list_chunks():
    """Lista todos os arquivos de chunk no diretório de mapa."""
    from zmanager.app.application.services.map_cleaner_service import (
        MapCleanerService,
    )
    svc = MapCleanerService()
    chunks = svc.list_chunks()
    return {"total": len(chunks), "files": chunks}


@router.post("/clean")
async def clean_map(body: CleanRequest):
    """
    Remove arquivos de chunk não protegidos.

    Use dry_run=true para simular sem deletar.
    protected_coords é uma lista de coordenadas [[x, y], ...] a preservar.
    """
    from zmanager.app.application.services.map_cleaner_service import (
        MapCleanerService,
    )
    svc = MapCleanerService()
    result = svc.clean(
        dry_run=body.dry_run,
        protected_coords=body.protected_coords or [],
    )
    return {
        "dry_run": result.dry_run,
        "total_files": result.total_files,
        "deleted_files": result.deleted_files,
        "protected_files": result.protected_files,
        "deleted_paths": result.deleted_paths
        if body.dry_run
        else [f"({result.deleted_files} arquivos removidos)"],
    }
