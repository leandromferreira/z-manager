"""Serviço de gerenciamento de arquivos de log do servidor."""

import logging
from collections import deque
from pathlib import Path

from zmanager import config
from zmanager.app.domain.entities import LogFile

log = logging.getLogger(__name__)

_ALLOWED_EXTENSIONS = {".txt", ".log"}


def _is_safe_path(base: Path, target: Path) -> bool:
    """Garante que o caminho alvo está dentro do diretório base."""
    try:
        target.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


class LogService:
    """Lista, lê e mescla arquivos de log do servidor."""

    def __init__(self, log_dir: str | None = None):
        self._log_dir = Path(log_dir or config.SERVER_LOG_DIR)

    def list_files(self) -> list[LogFile]:
        """Retorna todos os arquivos de log disponíveis."""
        if not self._log_dir.exists():
            log.warning("Diretório de logs não encontrado: %s", self._log_dir)
            return []
        files = []
        for path in sorted(self._log_dir.iterdir()):
            if path.is_file() and path.suffix in _ALLOWED_EXTENSIONS:
                stat = path.stat()
                files.append(
                    LogFile(
                        name=path.name,
                        path=str(path),
                        size_bytes=stat.st_size,
                        modified_at=__import__("datetime").datetime.fromtimestamp(
                            stat.st_mtime
                        ),
                    )
                )
        return files

    def read_file(self, filename: str) -> str:
        """Lê o conteúdo completo de um arquivo de log."""
        path = self._resolve(filename)
        return path.read_text(encoding="utf-8", errors="replace")

    def tail(self, filename: str, lines: int = 50) -> list[str]:
        """Retorna as últimas N linhas de um arquivo de log."""
        path = self._resolve(filename)
        buf: deque[str] = deque(maxlen=lines)
        with path.open(encoding="utf-8", errors="replace") as f:
            for line in f:
                buf.append(line.rstrip("\n"))
        return list(buf)

    def merge(self, filenames: list[str]) -> str:
        """Concatena múltiplos arquivos de log em uma string."""
        parts = []
        for name in filenames:
            try:
                path = self._resolve(name)
                parts.append(f"=== {name} ===\n")
                parts.append(path.read_text(encoding="utf-8", errors="replace"))
                parts.append("\n")
            except Exception as e:
                log.warning("Falha ao ler %s para merge: %s", name, e)
        return "".join(parts)

    def get_path(self, filename: str) -> Path:
        """Retorna o Path validado de um arquivo de log."""
        return self._resolve(filename)

    def _resolve(self, filename: str) -> Path:
        path = (self._log_dir / filename).resolve()
        if not _is_safe_path(self._log_dir, path):
            raise PermissionError(
                f"Acesso negado: {filename} fora do diretório de logs"
            )
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {filename}")
        if path.suffix not in _ALLOWED_EXTENSIONS:
            raise ValueError(f"Extensão não permitida: {path.suffix}")
        return path
