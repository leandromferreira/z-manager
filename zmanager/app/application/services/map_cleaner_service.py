"""Serviço de limpeza de arquivos de mapa não utilizados."""

import logging
import re
from pathlib import Path

from zmanager import config
from zmanager.app.domain.entities import MapCleanResult

log = logging.getLogger(__name__)

# Padrão de chunk do PZ: X_Y_chunkdata.bin ou X_Y.bin
_CHUNK_PATTERN = re.compile(r"^(-?\d+)_(-?\d+)")
# Raio de proteção ao redor de safehouses (em chunks de 10 tiles)
_SAFEHOUSE_RADIUS_CHUNKS = 2
# Raio de proteção ao redor de carros reclamados
_CAR_RADIUS_CHUNKS = 1


def _chunk_coords(filename: str) -> tuple[int, int] | None:
    """Extrai coordenadas X, Y do nome de um arquivo de chunk."""
    m = _CHUNK_PATTERN.match(Path(filename).stem)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None


def _in_radius(
    cx: int, cy: int, px: int, py: int, radius: int
) -> bool:
    return abs(cx - px) <= radius and abs(cy - py) <= radius


class MapCleanerService:
    """Remove arquivos de chunk de mapa sem jogadores ou estruturas próximas."""

    def __init__(self, map_dir: str | None = None):
        self._map_dir = Path(
            map_dir or config.MAP_DIR
        ) / config.SERVER_NAME

    def clean(
        self,
        dry_run: bool = True,
        protected_coords: list[tuple[int, int]] | None = None,
    ) -> MapCleanResult:
        """
        Remove arquivos .bin não protegidos.

        Args:
            dry_run: Se True, apenas simula sem deletar.
            protected_coords: Lista de coords (chunk_x, chunk_y) a preservar.
        """
        if not self._map_dir.exists():
            log.warning("Diretório de mapa não encontrado: %s", self._map_dir)
            return MapCleanResult(
                total_files=0,
                deleted_files=0,
                protected_files=0,
                dry_run=dry_run,
            )

        protected = set(protected_coords or [])
        bin_files = list(self._map_dir.glob("**/*.bin"))
        total = len(bin_files)
        deleted_paths: list[str] = []
        protected_count = 0

        for fpath in bin_files:
            coords = _chunk_coords(fpath.name)
            if coords is None:
                protected_count += 1
                continue

            cx, cy = coords
            is_protected = any(
                _in_radius(cx, cy, px, py, _SAFEHOUSE_RADIUS_CHUNKS)
                for px, py in protected
            )

            if is_protected:
                protected_count += 1
                continue

            deleted_paths.append(str(fpath))
            if not dry_run:
                try:
                    fpath.unlink()
                    log.debug("Removido: %s", fpath)
                except OSError as e:
                    log.warning("Não foi possível remover %s: %s", fpath, e)

        return MapCleanResult(
            total_files=total,
            deleted_files=len(deleted_paths),
            protected_files=protected_count,
            deleted_paths=deleted_paths,
            dry_run=dry_run,
        )

    def list_chunks(self) -> list[str]:
        """Lista todos os arquivos .bin no diretório de mapa."""
        if not self._map_dir.exists():
            return []
        return [str(p) for p in self._map_dir.glob("**/*.bin")]
