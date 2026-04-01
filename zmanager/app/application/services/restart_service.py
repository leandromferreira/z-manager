"""Serviço de reinício do servidor com avisos progressivos."""

import asyncio
import logging
import subprocess

from zmanager.app.domain.ports.notifier import Notifier
from zmanager.app.domain.ports.server_commands import ServerCommands

log = logging.getLogger(__name__)

_WARNINGS = [
    (600, "O servidor será reiniciado em 10 minutos!"),
    (300, "O servidor será reiniciado em 5 minutos!"),
    (60, "O servidor será reiniciado em 1 minuto!"),
    (15, "O servidor será reiniciado em 15 segundos!"),
]


class RestartService:
    """Reinicia o servidor com avisos progressivos e notificações."""

    def __init__(
        self,
        server_commands: ServerCommands,
        notifier: Notifier | None = None,
    ):
        self._server = server_commands
        self._notifier = notifier
        self._restart_task: asyncio.Task | None = None

    async def restart_now(self, reason: str | None = None) -> bool:
        """Reinicia imediatamente via comando RCON/bash."""
        msg = f"Reiniciando servidor agora. Motivo: {reason or 'manual'}"
        log.info(msg)
        if self._notifier:
            await self._notifier.send_message(msg, channel="discord")
        try:
            await self._server.execute_command("quit")
            return True
        except Exception as e:
            log.exception("Erro ao reiniciar: %s", e)
            return False

    async def graceful_restart(self, reason: str = "reinício agendado") -> bool:
        """Envia avisos progressivos e depois reinicia."""
        if self._restart_task and not self._restart_task.done():
            log.warning("Reinício já em andamento, ignorando.")
            return False

        self._restart_task = asyncio.create_task(
            self._restart_sequence(reason)
        )
        return True

    async def _restart_sequence(self, reason: str) -> None:
        log.info("Iniciando sequência de reinício: %s", reason)
        if self._notifier:
            await self._notifier.send_message(
                f"Reinício agendado iniciado. Motivo: {reason}",
                channel="discord",
            )

        prev_delay = 0
        for delay, message in _WARNINGS:
            sleep_time = delay - prev_delay
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
            prev_delay = delay
            log.info("Aviso de reinício: %s", message)
            try:
                await self._server.send_message(message)
            except Exception as e:
                log.warning("Falha ao enviar aviso: %s", e)
            if self._notifier:
                await self._notifier.send_message(message, channel="discord")

        remaining = _WARNINGS[-1][0]
        await asyncio.sleep(remaining)

        log.info("Executando reinício do servidor.")
        try:
            await self._server.execute_command("quit")
        except Exception as e:
            log.exception("Erro ao executar quit: %s", e)

    async def restart_app(self) -> bool:
        """Reinicia a aplicação gerenciadora via systemd."""
        try:
            subprocess.Popen(
                ["systemctl", "restart", "z-manager"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            log.info("Reinício da aplicação solicitado via systemd")
            return True
        except Exception as e:
            log.exception("Erro ao reiniciar aplicação: %s", e)
            return False
