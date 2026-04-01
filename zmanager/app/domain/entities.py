"""Entidades de domínio do gerenciador PZ."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


# -- Enums --------------------------------------------------------------------

class UserRole(str, Enum):
    ADMIN = "ADMIN"
    PLAYER = "PLAYER"


class SkillType(str, Enum):
    AIMING = "Aiming"
    CARPENTRY = "Carpentry"
    COOKING = "Cooking"
    FARMING = "Farming"
    FIRST_AID = "FirstAid"
    FISHING = "Fishing"
    FORAGING = "Foraging"
    MECHANICS = "Mechanics"
    METALWORKING = "Metalworking"
    TAILORING = "Tailoring"
    TRAPPING = "Trapping"
    ELECTRICIAN = "Electrician"
    BLADE = "Blade"
    BLUNT = "Blunt"
    AXE = "Axe"
    SPEAR = "Spear"
    MAINTENANCE = "Maintenance"
    LONG_BLADE = "LongBlade"
    SHORT_BLADE = "ShortBlade"
    LONG_BLUNT = "LongBlunt"
    SHORT_BLUNT = "ShortBlunt"
    NIMBLE = "Nimble"
    SNEAKING = "Sneaking"
    SPRINTING = "Sprinting"
    STRENGTH = "Strength"
    FITNESS = "Fitness"
    DOCTOR = "Doctor"
    LIGHTFOOT = "Lightfoot"
    RELOADING = "Reloading"
    SMOKING = "Smoking"
    PANICKING = "Panicking"
    BOREDOM = "Boredom"


# -- Comandos e status do servidor --------------------------------------------

@dataclass
class ServerCommand:
    command: str
    executed: bool = False
    result: str | None = None
    error: str | None = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ServerStatus:
    is_running: bool
    pid: int | None = None
    uptime: float | None = None
    last_check: datetime = field(default_factory=datetime.now)


# -- Notificações -------------------------------------------------------------

@dataclass
class Notification:
    message: str
    channel: str = "default"
    priority: str = "normal"
    color: int | None = None
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)


# -- Entidades de jogo --------------------------------------------------------

@dataclass
class SkillData:
    name: str
    level: int = 0
    xp: float = 0.0


@dataclass
class CharacterData:
    """Snapshot de personagem recebido via endpoint de zombie kills."""

    steam_id: str
    name: str
    zombie_kills: int = 0
    survival_hours: float = 0.0
    x: float | None = None
    y: float | None = None
    z: float | None = None
    health: float | None = None
    is_infected: bool = False
    skills: list[SkillData] = field(default_factory=list)


@dataclass
class LeaderboardEntry:
    rank: int
    steam_id: str
    character_name: str
    zombie_kills: int
    survival_hours: float


@dataclass
class SeasonInfo:
    id: int
    name: str
    is_active: bool
    start_date: datetime
    end_date: datetime | None = None
    description: str | None = None


@dataclass
class MapCleanResult:
    total_files: int
    deleted_files: int
    protected_files: int
    deleted_paths: list[str] = field(default_factory=list)
    dry_run: bool = False


@dataclass
class LogFile:
    name: str
    path: str
    size_bytes: int
    modified_at: datetime
