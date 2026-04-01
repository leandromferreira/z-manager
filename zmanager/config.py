"""Configuração via variáveis de ambiente."""

import os

# ─── Servidor HTTP ────────────────────────────────────────────────────────────
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8080"))

# ─── RCON ─────────────────────────────────────────────────────────────────────
RCON_HOST = os.getenv("RCON_HOST", "localhost")
RCON_PORT = int(os.getenv("RCON_PORT", "27015"))
RCON_PASSWORD = os.getenv("RCON_PASSWORD", "")

# ─── Arquivo de controle (fallback) ──────────────────────────────────────────
ZOMBOID_CONTROL_FILE = os.getenv("ZOMBOID_CONTROL_FILE", "/opt/pzserver/zomboid.control")

# ─── Diretórios do servidor ───────────────────────────────────────────────────
SERVER_NAME = os.getenv("SERVER_NAME", "servertest")
SERVER_LOG_DIR = os.getenv("SERVER_LOG_DIR", "/opt/pzserver/Zomboid/Logs")
SERVER_DATA_DIR = os.getenv("SERVER_DATA_DIR", "/opt/pzserver/Zomboid")
MAP_DIR = os.getenv("MAP_DIR", "/opt/pzserver/Zomboid/Saves/Multiplayer")
SERVER_BACKUP_DIR = os.getenv("SERVER_BACKUP_DIR", "/opt/pzserver/backups")

# ─── Segurança ────────────────────────────────────────────────────────────────
WIPE_PASSWORD = os.getenv("WIPE_PASSWORD", "")
API_KEY = os.getenv("API_KEY", "")

# ─── Discord ──────────────────────────────────────────────────────────────────
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
DISCORD_USERNAME = os.getenv("DISCORD_USERNAME", "PZ Manager")

# ─── Reinício agendado ───────────────────────────────────────────────────────
SCHEDULED_RESTART_ENABLED = os.getenv("SCHEDULED_RESTART_ENABLED", "true").lower() == "true"
SCHEDULED_RESTART_HOUR = int(os.getenv("SCHEDULED_RESTART_HOUR", "6"))
SCHEDULED_RESTART_MINUTE = int(os.getenv("SCHEDULED_RESTART_MINUTE", "0"))
SCHEDULED_RESTART_TIMEZONE = os.getenv("SCHEDULED_RESTART_TIMEZONE", "America/Sao_Paulo")

# ─── Monitor ──────────────────────────────────────────────────────────────────
LOG_FILE_PATH = os.getenv("LOG_FILE_PATH")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
MONITOR_CHECK_INTERVAL = int(os.getenv("MONITOR_CHECK_INTERVAL", "60"))

# ─── Banco de dados ───────────────────────────────────────────────────────────
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///zomboid.db")

# ─── Ambiente ─────────────────────────────────────────────────────────────────
ENVIRONMENT = os.getenv("ENVIRONMENT", "dev").lower()

# ─── Economia in-game ────────────────────────────────────────────────────────
ZOMBIE_KILL_COINS = int(os.getenv("ZOMBIE_KILL_COINS", "6"))
SOFT_WIPE_FACTOR = float(os.getenv("SOFT_WIPE_FACTOR", "0.31"))
SOFT_WIPE_MIN_COST = int(os.getenv("SOFT_WIPE_MIN_COST", "3000"))


def is_production() -> bool:
    return ENVIRONMENT == "prod"


def is_development() -> bool:
    return ENVIRONMENT == "dev"
