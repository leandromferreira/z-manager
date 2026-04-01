"""Execução de comandos via arquivo de controle (zomboid.control)."""

import asyncio
import logging
from pathlib import Path

from zmanager.app.domain.entities import ServerCommand, ServerStatus

log = logging.getLogger(__name__)


def _parse_uptime(etime_str: str) -> float | None:
    """Converte saída etime do ps (HH:MM:SS ou MM:SS) para segundos."""
    parts = etime_str.strip().split(":")
    try:
        if len(parts) == 3:
            return (
                int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
            )
        if len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
    except ValueError:
        pass
    return None


class BashAdapter:
    """Envia comandos escrevendo no arquivo de controle e verifica processo."""

    def __init__(
        self,
        control_file_path: str = "/opt/pzserver/zomboid.control",
    ):
        self.control_path = Path(control_file_path)
        self.control_path.parent.mkdir(parents=True, exist_ok=True)

    async def execute_command(self, command: str) -> ServerCommand:
        cmd = ServerCommand(command=command)
        try:
            with open(self.control_path, "a", encoding="utf-8") as f:
                f.write(f"{command}\n")
            cmd.executed = True
            cmd.result = f"Comando escrito em {self.control_path}"
            log.info("Comando via arquivo de controle: %s", command)
        except OSError as e:
            cmd.error = str(e)
            log.exception("Erro ao executar comando via arquivo")
            raise
        return cmd

    async def get_server_status(self) -> ServerStatus:
        try:
            proc = await asyncio.create_subprocess_exec(
                "pgrep", "-f", "ProjectZomboid",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
            )
            out, _ = await proc.communicate()
            if not out:
                return ServerStatus(is_running=False)

            pid = int(out.decode().strip().split("\n")[0])
            uptime = None
            proc_etime = await asyncio.create_subprocess_exec(
                "ps", "-o", "etime=", "-p", str(pid),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
            )
            etime_out, _ = await proc_etime.communicate()
            if etime_out:
                uptime = _parse_uptime(etime_out.decode())
            return ServerStatus(is_running=True, pid=pid, uptime=uptime)
        except Exception as e:
            log.debug("Status servidor: %s", e)
            return ServerStatus(is_running=False)

    async def send_message(self, message: str) -> bool:
        try:
            r = await self.execute_command(f'say "{message}"')
            return r.executed and r.error is None
        except Exception:
            return False
