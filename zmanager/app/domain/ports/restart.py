"""Contrato para reinício do servidor (duck typing)."""

from typing import Protocol


class Restarter(Protocol):
    """Quem implementa orquestra o reinício do servidor."""

    async def restart(self, reason: str | None = None) -> bool: ...
    async def graceful_restart(
        self, warning_message: str, delay_seconds: int = 60
    ) -> bool: ...
