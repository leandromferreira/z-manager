"""Processa dados de kills de zumbis recebidos do servidor."""

import asyncio
import logging

from zmanager import config
from zmanager.app.infrastructure.database.repositories import (
    CharacterRepository,
    PlayerStatsRepository,
    SeasonRepository,
    UserRepository,
)

log = logging.getLogger(__name__)

_char_repo = CharacterRepository()
_user_repo = UserRepository()
_season_repo = SeasonRepository()
_stats_repo = PlayerStatsRepository()


def _reconstruct_steam_id(high: int, low: int) -> str:
    """Reconstrói Steam ID a partir dos componentes high/low."""
    steam_id = (high * 4_294_967_296) + low
    return str(steam_id)


class ZombieKillsService:
    """Ingere eventos de kills do servidor e atualiza o banco."""

    def process_batch(self, entries: list[dict]) -> dict:
        """Processa uma lista de snapshots de personagens."""
        from zmanager.database import get_db

        processed = 0
        errors = 0

        with get_db() as db:
            active_season = _season_repo.get_active(db)
            season_id = active_season.id if active_season else None

            for entry in entries:
                try:
                    self._process_entry(db, entry, season_id)
                    processed += 1
                except Exception as e:
                    log.warning("Erro ao processar entrada: %s — %s", entry, e)
                    errors += 1

        return {"processed": processed, "errors": errors}

    def _process_entry(
        self, db, entry: dict, season_id: int | None
    ) -> None:
        high = int(entry.get("steamIdHigh", 0))
        low = int(entry.get("steamIdLow", 0))
        steam_id = _reconstruct_steam_id(high, low)
        username = entry.get("username", steam_id)
        name = entry.get("characterName", entry.get("name", username))
        kills = int(entry.get("zombieKills", entry.get("kills", 0)))
        survival_hours = float(entry.get("survivalHours", 0.0))

        pos = entry.get("position", {})
        x = pos.get("x") if pos else entry.get("x")
        y = pos.get("y") if pos else entry.get("y")
        z = pos.get("z") if pos else entry.get("z")
        health = entry.get("health")
        is_infected = bool(entry.get("isInfected", False))

        raw_skills = entry.get("skills", {})
        skills: list[dict] = []
        if isinstance(raw_skills, dict):
            for skill_name, skill_data in raw_skills.items():
                if isinstance(skill_data, dict):
                    skills.append({
                        "name": skill_name,
                        "level": skill_data.get("level", 0),
                        "xp": skill_data.get("xp", 0.0),
                    })
                else:
                    skills.append({"name": skill_name, "level": 0, "xp": 0.0})

        user = _user_repo.get_or_create(db, steam_id, username)
        char = _char_repo.upsert(
            db,
            steam_id=steam_id,
            name=name,
            season_id=season_id,
            zombie_kills=kills,
            survival_hours=survival_hours,
            x=x,
            y=y,
            z=z,
            health=health,
            is_infected=is_infected,
            skills=skills,
        )

        coins_earned = kills * config.ZOMBIE_KILL_COINS
        if coins_earned > 0:
            _stats_repo.add_coins(db, user.id, coins_earned)
        _stats_repo.add_kills(db, user.id, kills)

        log.debug(
            "Personagem %s: %d kills, %d moedas", name, kills, coins_earned
        )
