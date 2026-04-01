"""Contrato para envio de notificações (duck typing)."""

from typing import Protocol

from zmanager.app.domain.entities import Notification


class Notifier(Protocol):
    async def send(self, notification: Notification) -> bool: ...

    async def send_message(
        self, message: str, channel: str = "default"
    ) -> bool: ...
