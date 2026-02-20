"""Monitora status e logs do servidor; notifica em eventos."""

import asyncio
import logging

from zmanager.app.domain.ports.notifier import Notifier
from zmanager.app.domain.ports.server_commands import ServerCommands
from zmanager.app.infrastructure.adapters.log_tail_adapter import LogTailAdapter

log = logging.getLogger(__name__)


class MonitorService:
    """Loop de status + tail de log; notifier opcional."""

    def __init__(
        self,
        server_commands: ServerCommands,
        log_tail: LogTailAdapter,
        notifier: Notifier | None = None,
        check_interval: int = 60,
    ):
        self._server = server_commands
        self._log_tail = log_tail
        self._notifier = notifier
        self._interval = check_interval
        self._running = False
        self._task: asyncio.Task | None = None
        self._last_running: bool | None = None
        self._log_tail.set_callback(self._on_line)

    def _on_line(self, line: str) -> None:
        if "ERROR" not in line.upper() and "CRITICAL" not in line.upper():
            return
        log.warning("Log: %s", line[:200])
        if self._notifier:
            asyncio.create_task(
                self._notifier.send_message(
                    f"Erro no servidor: {line[:200]}", channel="discord"
                )
            )

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        await self._log_tail.start()
        self._task = asyncio.create_task(self._loop())
        log.info("Monitor iniciado")

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        await self._log_tail.stop()
        log.info("Monitor parado")

    async def _loop(self) -> None:
        while self._running:
            try:
                status = await self._server.get_server_status()
                if self._last_running is not None and self._last_running != status.is_running:
                    msg = "Servidor iniciado" if status.is_running else "Servidor parado"
                    log.info(msg)
                    if self._notifier:
                        ch = "discord" if status.is_running else "log"
                        await self._notifier.send_message(msg, channel=ch)
                self._last_running = status.is_running
            except Exception as e:
                log.debug("Monitor: %s", e)
            await asyncio.sleep(self._interval)
