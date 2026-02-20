"""Entidades de domínio."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class ServerCommand:
    """Resultado da execução de um comando no servidor."""

    command: str
    executed: bool = False
    result: str | None = None
    error: str | None = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ServerStatus:
    """Status atual do servidor."""

    is_running: bool
    pid: int | None = None
    uptime: float | None = None  # segundos
    last_check: datetime = field(default_factory=datetime.now)


@dataclass
class Notification:
    """Notificação a enviar (ex.: Discord, log)."""

    message: str
    channel: str = "default"
    priority: str = "normal"
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)
