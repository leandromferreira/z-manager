"""Configuração via variáveis de ambiente."""

import os

# Servidor HTTP
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8080"))

# Zomboid
ZOMBOID_CONTROL_FILE = os.getenv(
    "ZOMBOID_CONTROL_FILE", "/opt/pzserver/zomboid.control"
)

# RCON
RCON_HOST = os.getenv("RCON_HOST", "localhost")
RCON_PORT = int(os.getenv("RCON_PORT", "27015"))
RCON_PASSWORD = os.getenv("RCON_PASSWORD", "")

# Discord
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
DISCORD_USERNAME = os.getenv("DISCORD_USERNAME", "PZ Manager")

# Log e monitor
LOG_FILE_PATH = os.getenv("LOG_FILE_PATH")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
MONITOR_CHECK_INTERVAL = int(os.getenv("MONITOR_CHECK_INTERVAL", "60"))

# Ambiente
ENVIRONMENT = os.getenv("ENVIRONMENT", "dev").lower()


def is_production() -> bool:
    return ENVIRONMENT == "prod"


def is_development() -> bool:
    return ENVIRONMENT == "dev"
