"""Ponto de entrada da aplicação PZ Manager."""

import logging
import sys

from zmanager import config
from zmanager.app.application.services.monitor_service import MonitorService
from zmanager.app.application.services.restart_service import RestartService
from zmanager.app.application.services.server_service import ServerService
from zmanager.app.infrastructure.adapters.bash_adapter import BashAdapter
from zmanager.app.infrastructure.adapters.discord_webhook_adapter import (
    DiscordWebhookAdapter,
)
from zmanager.app.infrastructure.adapters.log_tail_adapter import LogTailAdapter
from zmanager.app.infrastructure.adapters.rcon_adapter import RconAdapter
from zmanager.app.presentation.api import app
from zmanager.database import init_db

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

log = logging.getLogger(__name__)


def _make_server_commands():
    if config.RCON_PASSWORD:
        try:
            log.info("Usando RCON para comandos")
            return RconAdapter(
                host=config.RCON_HOST,
                port=config.RCON_PORT,
                password=config.RCON_PASSWORD,
            )
        except ImportError:
            log.warning("RCON indisponível, usando arquivo de controle")
    log.info("Usando arquivo de controle para comandos")
    return BashAdapter(control_file_path=config.ZOMBOID_CONTROL_FILE)


def _make_notifier():
    if not config.DISCORD_WEBHOOK_URL:
        return None
    try:
        log.info("Discord webhook configurado")
        return DiscordWebhookAdapter(
            webhook_url=config.DISCORD_WEBHOOK_URL,
            username=config.DISCORD_USERNAME,
        )
    except ImportError:
        log.warning("aiohttp não instalado; Discord desabilitado")
    except Exception as e:
        log.error("Discord webhook: %s", e)
    return None


def _make_scheduler(restart_service: RestartService):
    if not config.SCHEDULED_RESTART_ENABLED:
        return None
    try:
        from apscheduler.schedulers.asyncio import AsyncIOScheduler

        scheduler = AsyncIOScheduler(timezone=config.SCHEDULED_RESTART_TIMEZONE)
        scheduler.add_job(
            restart_service.graceful_restart,
            trigger="cron",
            hour=config.SCHEDULED_RESTART_HOUR,
            minute=config.SCHEDULED_RESTART_MINUTE,
            kwargs={"reason": "reinício diário agendado"},
        )
        log.info(
            "Reinício agendado: %02d:%02d (%s)",
            config.SCHEDULED_RESTART_HOUR,
            config.SCHEDULED_RESTART_MINUTE,
            config.SCHEDULED_RESTART_TIMEZONE,
        )
        return scheduler
    except ImportError:
        log.warning("apscheduler não instalado; reinício agendado desabilitado")
        return None


def main():
    log.info("Iniciando PZ Manager...")
    log.info(
        "Ambiente: %s | %s:%s",
        config.ENVIRONMENT,
        config.SERVER_HOST,
        config.SERVER_PORT,
    )

    init_db()

    server_commands = _make_server_commands()
    notifier = _make_notifier()
    server_service = ServerService(server_commands, notifier)
    restart_service = RestartService(server_commands, notifier)

    monitor_service = None
    if config.LOG_FILE_PATH:
        log_tail = LogTailAdapter(config.LOG_FILE_PATH)
        monitor_service = MonitorService(
            server_commands,
            log_tail,
            notifier=notifier,
            check_interval=config.MONITOR_CHECK_INTERVAL,
        )
        log.info("Monitor de log: %s", config.LOG_FILE_PATH)

    scheduler = _make_scheduler(restart_service)

    app.state.server_service = server_service
    app.state.restart_service = restart_service
    app.state.monitor_service = monitor_service
    app.state.scheduler = scheduler

    try:
        import uvicorn
    except ImportError:
        log.error("uvicorn não instalado. Rode: uv sync")
        sys.exit(1)

    uvicorn.run(
        app,
        host=config.SERVER_HOST,
        port=config.SERVER_PORT,
        log_level=config.LOG_LEVEL.lower(),
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log.info("Interrompido pelo usuário")
        sys.exit(0)
    except Exception as e:
        log.exception("Erro fatal: %s", e)
        sys.exit(1)