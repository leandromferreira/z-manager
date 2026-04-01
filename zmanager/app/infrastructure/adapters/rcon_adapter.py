"""Comandos no servidor via RCON (zomboid-rcon ou rcon genérico)."""

import asyncio
import logging
from typing import Any

from zmanager.app.domain.entities import ServerCommand, ServerStatus

log = logging.getLogger(__name__)

_zomboid_rcon: Any = None
_rcon_client: Any = None

try:
    from zomboid_rcon import ZomboidRCON
    _zomboid_rcon = ZomboidRCON
except ImportError:
    try:
        from rcon import Client
        _rcon_client = Client
    except ImportError:
        log.warning("zomboid-rcon e rcon não instalados; RCON indisponível.")


class RconAdapter:
    """Envia comandos e verifica status via RCON."""

    def __init__(
        self,
        host: str = "localhost",
        port: int = 27015,
        password: str = "",
        timeout: int = 5,
    ):
        if _zomboid_rcon is None and _rcon_client is None:
            raise ImportError(
                "Instale: pip install zomboid-rcon ou pip install rcon"
            )
        self.host = host
        self.port = port
        self.password = password
        self.timeout = timeout
        self._client: Any = None
        self._use_zomboid = _zomboid_rcon is not None

    def _connect(self) -> None:
        if self._client is not None:
            return
        if self._use_zomboid:
            self._client = _zomboid_rcon(
                ip=self.host, port=self.port, password=self.password
            )
        else:
            self._client = _rcon_client(
                self.host,
                self.port,
                passwd=self.password,
                timeout=self.timeout,
            )

    async def _run_sync(self, fn, *args):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, fn, *args)

    async def execute_command(self, command: str) -> ServerCommand:
        cmd = ServerCommand(command=command)
        try:
            self._connect()
            if self._use_zomboid:
                result_obj = await self._run_sync(
                    self._client.run, command
                )
                result = getattr(result_obj, "response", str(result_obj))
            else:
                result = await self._run_sync(self._client.run, command)
            cmd.executed = True
            cmd.result = result
            log.info("Comando via RCON: %s", command)
        except Exception as e:
            cmd.error = str(e)
            self._client = None
            log.exception("Erro RCON")
            raise
        return cmd

    async def get_server_status(self) -> ServerStatus:
        try:
            self._connect()
            if self._use_zomboid:
                try:
                    await self._run_sync(self._client.players)
                except Exception:
                    await self._run_sync(self._client.run, "version")
            else:
                await self._run_sync(self._client.run, "version")
            return ServerStatus(is_running=True)
        except Exception as e:
            log.debug("Status RCON: %s", e)
            self._client = None
            return ServerStatus(is_running=False)

    async def send_message(self, message: str) -> bool:
        try:
            r = await self.execute_command(f'say "{message}"')
            return r.executed and r.error is None
        except Exception:
            return False

    def close(self) -> None:
        if self._client is None:
            return
        try:
            if hasattr(self._client, "close"):
                self._client.close()
        finally:
            self._client = None

