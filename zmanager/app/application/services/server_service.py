"""Orquestra comandos no servidor e notificações opcionais."""

import logging

from zmanager.app.domain.entities import ServerCommand, ServerStatus
from zmanager.app.domain.ports.notifier import Notifier
from zmanager.app.domain.ports.server_commands import ServerCommands

log = logging.getLogger(__name__)


class ServerService:
    """Ações no servidor; notifier opcional para Discord/log."""

    def __init__(
        self,
        server_commands: ServerCommands,
        notifier: Notifier | None = None,
    ):
        self._server = server_commands
        self._notifier = notifier

    async def execute_command(
        self, command: str, notify: bool = False
    ) -> ServerCommand:
        result = await self._server.execute_command(command)
        if notify and self._notifier:
            status = (
                "ok" if (result.executed and not result.error) else "erro"
            )
            await self._notifier.send_message(
                f"Comando: {command} -> {status}", channel="log"
            )
        return result

    async def send_message(
        self, message: str, notify: bool = True
    ) -> bool:
        ok = await self._server.send_message(message)
        if notify and self._notifier and ok:
            await self._notifier.send_message(
                f"Enviado ao servidor: {message}", channel="log"
            )
        return ok

    async def get_status(self) -> ServerStatus:
        try:
            return await self._server.get_server_status()
        except Exception as e:
            log.debug("Status: %s", e)
            return ServerStatus(is_running=False)
