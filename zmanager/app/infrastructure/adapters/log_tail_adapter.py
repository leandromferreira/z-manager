"""Monitoramento contínuo de arquivo de log (tail)."""

import asyncio
import logging
from pathlib import Path
from typing import Callable

log = logging.getLogger(__name__)


class LogTailAdapter:
    """Lê novas linhas de um arquivo de log e chama um callback."""

    def __init__(
        self,
        log_file_path: str,
        callback: Callable[[str], None] | None = None,
    ):
        self.log_path = Path(log_file_path)
        self.callback = callback
        self._running = False
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._tail_loop())
        log.info("Monitorando log: %s", self.log_path)

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        log.info("Monitor de log parado")

    async def _tail_loop(self) -> None:
        if not self.log_path.exists():
            log.warning("Arquivo não existe: %s", self.log_path)
            return

        with open(
            self.log_path, "r", encoding="utf-8", errors="ignore"
        ) as f:
            f.seek(0, 2)
            while self._running:
                line = f.readline()
                if line:
                    line = line.strip()
                    if line and self.callback:
                        try:
                            if asyncio.iscoroutinefunction(self.callback):
                                await self.callback(line)  # type: ignore
                            else:
                                self.callback(line)
                        except Exception as e:
                            log.error("Callback log: %s", e)
                    await asyncio.sleep(0.1)
                else:
                    await asyncio.sleep(1)

    def set_callback(self, callback: Callable[[str], None]) -> None:
        self.callback = callback
