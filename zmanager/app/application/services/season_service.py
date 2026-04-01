"""Serviço de gerenciamento de temporadas."""

import logging

from zmanager.app.domain.entities import LeaderboardEntry, SeasonInfo
from zmanager.app.infrastructure.database.repositories import (
    CharacterRepository,
    SeasonRepository,
)

log = logging.getLogger(__name__)

_season_repo = SeasonRepository()
_char_repo = CharacterRepository()


class SeasonService:
    """Cria e finaliza temporadas; gera leaderboards."""

    def get_current(self) -> SeasonInfo | None:
        from zmanager.database import get_db

        with get_db() as db:
            season = _season_repo.get_active(db)
            if not season:
                return None
            return SeasonInfo(
                id=season.id,
                name=season.name,
                is_active=season.is_active,
                start_date=season.start_date,
                end_date=season.end_date,
                description=season.description,
            )

    def list_all(self) -> list[SeasonInfo]:
        from zmanager.database import get_db

        with get_db() as db:
            seasons = _season_repo.list_all(db)
            return [
                SeasonInfo(
                    id=s.id,
                    name=s.name,
                    is_active=s.is_active,
                    start_date=s.start_date,
                    end_date=s.end_date,
                    description=s.description,
                )
                for s in seasons
            ]

    def new_season(
        self, name: str, description: str | None = None
    ) -> SeasonInfo:
        from zmanager.database import get_db

        with get_db() as db:
            season = _season_repo.create(db, name, description)
            log.info("Nova temporada criada: %s (id=%d)", name, season.id)
            return SeasonInfo(
                id=season.id,
                name=season.name,
                is_active=season.is_active,
                start_date=season.start_date,
                end_date=season.end_date,
                description=season.description,
            )

    def end_current(self) -> SeasonInfo | None:
        from zmanager.database import get_db

        with get_db() as db:
            season = _season_repo.end_active(db)
            if not season:
                return None
            log.info("Temporada encerrada: %s", season.name)
            return SeasonInfo(
                id=season.id,
                name=season.name,
                is_active=season.is_active,
                start_date=season.start_date,
                end_date=season.end_date,
            )

    def leaderboard_kills(
        self, season_id: int | None = None, limit: int = 10
    ) -> list[LeaderboardEntry]:
        from zmanager.database import get_db

        with get_db() as db:
            chars = _char_repo.leaderboard_by_kills(db, season_id, limit)
            return [
                LeaderboardEntry(
                    rank=i + 1,
                    steam_id=c.steam_id,
                    character_name=c.name,
                    zombie_kills=c.zombie_kills,
                    survival_hours=c.survival_hours,
                )
                for i, c in enumerate(chars)
            ]

    def leaderboard_hours(
        self, season_id: int | None = None, limit: int = 10
    ) -> list[LeaderboardEntry]:
        from zmanager.database import get_db

        with get_db() as db:
            chars = _char_repo.leaderboard_by_hours(db, season_id, limit)
            return [
                LeaderboardEntry(
                    rank=i + 1,
                    steam_id=c.steam_id,
                    character_name=c.name,
                    zombie_kills=c.zombie_kills,
                    survival_hours=c.survival_hours,
                )
                for i, c in enumerate(chars)
            ]
