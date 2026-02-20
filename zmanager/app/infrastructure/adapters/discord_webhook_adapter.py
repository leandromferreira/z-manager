"""Notificações via webhook do Discord."""

import logging
from typing import Any

from zmanager.app.domain.entities import Notification

log = logging.getLogger(__name__)

try:
    import aiohttp
except ImportError:
    aiohttp = None  # type: ignore
    log.warning("aiohttp não instalado; Discord webhook indisponível.")


class DiscordWebhookAdapter:
    """Envia mensagens para um canal Discord via webhook."""

    def __init__(self, webhook_url: str, username: str | None = None):
        if aiohttp is None:
            raise ImportError("Instale: pip install aiohttp")
        self.webhook_url = webhook_url
        self.username = username

    async def send(self, notification: Notification) -> bool:
        if notification.channel not in ("discord", "default"):
            log.warning("Canal %s ignorado por Discord", notification.channel)
            return False
        return await self.send_message(notification.message)

    async def send_message(self, message: str, channel: str = "default") -> bool:
        payload: dict[str, Any] = {"content": message}
        if self.username:
            payload["username"] = self.username

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(self.webhook_url, json=payload) as resp:
                    if resp.status == 204:
                        log.info("Mensagem enviada ao Discord")
                        return True
                    log.error("Discord %s: %s", resp.status, await resp.text())
                    return False
        except Exception as e:
            log.exception("Discord: %s", e)
            return False
