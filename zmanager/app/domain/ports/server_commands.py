"""Contrato para quem executa comandos no servidor (duck typing)."""

from typing import Protocol

from zmanager.app.domain.entities import ServerCommand, ServerStatus


class ServerCommands(Protocol):
    """Quem implementa executa comandos e consulta status do servidor."""

    async def execute_command(self, command: str) -> ServerCommand: ...
    async def get_server_status(self) -> ServerStatus: ...
    async def send_message(self, message: str) -> bool: ...
