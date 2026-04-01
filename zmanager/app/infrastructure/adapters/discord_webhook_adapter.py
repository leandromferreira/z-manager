"""Notificações via webhook do Discord com suporte a embeds."""

import logging
from datetime import datetime, timezone
from typing import Any

from zmanager.app.domain.entities import Notification

log = logging.getLogger(__name__)

try:
    import aiohttp
except ImportError:
    aiohttp = None  # type: ignore
    log.warning("aiohttp não instalado; Discord webhook indisponível.")

# Cores padrão por prioridade
_COLORS = {
    "info": 0x3498DB,
    "success": 0x2ECC71,
    "warning": 0xF39C12,
    "error": 0xE74C3C,
    "normal": 0x95A5A6,
}


class DiscordWebhookAdapter:
    """Envia mensagens e embeds para um canal Discord via webhook."""

    def __init__(self, webhook_url: str, username: str | None = None):
        if aiohttp is None:
            raise ImportError("Instale: pip install aiohttp")
        self.webhook_url = webhook_url
        self.username = username

    async def send(self, notification: Notification) -> bool:
        if notification.channel not in ("discord", "default"):
            return False
        color = notification.color or _COLORS.get(
            notification.priority, _COLORS["normal"]
        )
        return await self._send_embed(
            title=notification.message,
            color=color,
            timestamp=notification.timestamp,
        )

    async def send_message(
        self, message: str, channel: str = "default"
    ) -> bool:
        if channel not in ("discord", "default"):
            return False
        payload: dict[str, Any] = {"content": message}
        if self.username:
            payload["username"] = self.username
        return await self._post(payload)

    async def send_embed(
        self,
        title: str,
        description: str | None = None,
        color: int = 0x95A5A6,
        fields: list[dict[str, Any]] | None = None,
    ) -> bool:
        return await self._send_embed(
            title=title,
            description=description,
            color=color,
            fields=fields,
        )

    async def _send_embed(
        self,
        title: str,
        description: str | None = None,
        color: int = 0x95A5A6,
        fields: list[dict[str, Any]] | None = None,
        timestamp: datetime | None = None,
    ) -> bool:
        embed: dict[str, Any] = {"title": title, "color": color}
        if description:
            embed["description"] = description
        if fields:
            embed["fields"] = fields
        ts = timestamp or datetime.now(tz=timezone.utc)
        embed["timestamp"] = ts.isoformat()

        payload: dict[str, Any] = {"embeds": [embed]}
        if self.username:
            payload["username"] = self.username
        return await self._post(payload)

    async def _post(self, payload: dict[str, Any]) -> bool:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.webhook_url, json=payload
                ) as resp:
                    if resp.status in (200, 204):
                        log.info("Mensagem enviada ao Discord")
                        return True
                    body = await resp.text()
                    log.error("Discord %s: %s", resp.status, body)
                    return False
        except Exception as e:
            log.exception("Discord: %s", e)
            return False

