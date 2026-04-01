"""Endpoints de gerenciamento de logs do servidor."""

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse
from pydantic import BaseModel

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/logs", tags=["logs"])


class MergeRequest(BaseModel):
    filenames: list[str]


def _get_service():
    from zmanager.app.application.services.log_service import LogService
    return LogService()


@router.get("/list")
async def list_logs():
    """Lista todos os arquivos de log disponíveis."""
    svc = _get_service()
    files = svc.list_files()
    return [
        {
            "name": f.name,
            "size_bytes": f.size_bytes,
            "modified_at": f.modified_at.isoformat(),
        }
        for f in files
    ]


@router.get("/view/{filename}")
async def view_log(filename: str):
    """Retorna o conteúdo completo de um arquivo de log."""
    svc = _get_service()
    try:
        content = svc.read_file(filename)
        return PlainTextResponse(content)
    except FileNotFoundError:
        raise HTTPException(404, f"Arquivo não encontrado: {filename}")
    except (PermissionError, ValueError) as e:
        raise HTTPException(403, str(e))


@router.get("/tail/{filename}")
async def tail_log(filename: str, lines: int = 50):
    """Retorna as últimas N linhas de um arquivo de log."""
    svc = _get_service()
    try:
        tail_lines = svc.tail(filename, lines)
        return {"filename": filename, "lines": tail_lines}
    except FileNotFoundError:
        raise HTTPException(404, f"Arquivo não encontrado: {filename}")
    except (PermissionError, ValueError) as e:
        raise HTTPException(403, str(e))


@router.post("/merge")
async def merge_logs(body: MergeRequest):
    """Mescla múltiplos arquivos de log em uma única resposta."""
    svc = _get_service()
    content = svc.merge(body.filenames)
    return PlainTextResponse(content)


@router.get("/download/{filename}")
async def download_log(filename: str):
    """Faz download de um arquivo de log."""
    svc = _get_service()
    try:
        path = svc.get_path(filename)
        return FileResponse(
            str(path),
            media_type="text/plain",
            filename=filename,
        )
    except FileNotFoundError:
        raise HTTPException(404, f"Arquivo não encontrado: {filename}")
    except (PermissionError, ValueError) as e:
        raise HTTPException(403, str(e))
