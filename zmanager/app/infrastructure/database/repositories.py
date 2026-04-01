"""Repositórios de acesso ao banco de dados."""

import logging
from datetime import datetime

from sqlalchemy.orm import Session

from zmanager.app.infrastructure.database.models import (
    Character,
    CharacterSkill,
    PlayerStats,
    Season,
    SoftWipe,
    User,
)

log = logging.getLogger(__name__)


class SeasonRepository:
    def get_active(self, db: Session) -> Season | None:
        return (
            db.query(Season).filter(Season.is_active == True).first()
        )

    def get_by_id(self, db: Session, season_id: int) -> Season | None:
        return db.query(Season).filter(Season.id == season_id).first()

    def list_all(self, db: Session) -> list[Season]:
        return db.query(Season).order_by(Season.start_date.desc()).all()

    def create(
        self, db: Session, name: str, description: str | None = None
    ) -> Season:
        db.query(Season).filter(Season.is_active == True).update(
            {"is_active": False}
        )
        season = Season(name=name, description=description, is_active=True)
        db.add(season)
        db.flush()
        return season

    def end_active(self, db: Session) -> Season | None:
        season = self.get_active(db)
        if season:
            season.is_active = False
            season.end_date = datetime.utcnow()
            db.flush()
        return season


class UserRepository:
    def get_by_steam_id(
        self, db: Session, steam_id: str
    ) -> User | None:
        return (
            db.query(User).filter(User.steam_id == steam_id).first()
        )

    def get_or_create(
        self, db: Session, steam_id: str, username: str
    ) -> User:
        user = self.get_by_steam_id(db, steam_id)
        if not user:
            user = User(steam_id=steam_id, username=username)
            db.add(user)
            db.flush()
            stats = PlayerStats(user_id=user.id)
            db.add(stats)
            db.flush()
        return user

    def list_all(self, db: Session) -> list[User]:
        return db.query(User).order_by(User.created_at.desc()).all()

    def ban(
        self, db: Session, steam_id: str, reason: str | None = None
    ) -> User | None:
        user = self.get_by_steam_id(db, steam_id)
        if user:
            user.is_banned = True
            user.ban_reason = reason
            db.flush()
        return user

    def unban(self, db: Session, steam_id: str) -> User | None:
        user = self.get_by_steam_id(db, steam_id)
        if user:
            user.is_banned = False
            user.ban_reason = None
            db.flush()
        return user


class CharacterRepository:
    def get_by_steam_id_and_season(
        self, db: Session, steam_id: str, season_id: int | None
    ) -> Character | None:
        q = db.query(Character).filter(Character.steam_id == steam_id)
        if season_id:
            q = q.filter(Character.season_id == season_id)
        return q.first()

    def upsert(
        self,
        db: Session,
        steam_id: str,
        name: str,
        season_id: int | None,
        zombie_kills: int,
        survival_hours: float,
        x: float | None,
        y: float | None,
        z: float | None,
        health: float | None,
        is_infected: bool,
        skills: list[dict],
    ) -> Character:
        char = self.get_by_steam_id_and_season(db, steam_id, season_id)
        if not char:
            char = Character(steam_id=steam_id, season_id=season_id)
            db.add(char)

        char.name = name
        char.zombie_kills = zombie_kills
        char.survival_hours = survival_hours
        char.x = x
        char.y = y
        char.z = z
        char.health = health
        char.is_infected = is_infected
        char.updated_at = datetime.utcnow()
        db.flush()

        db.query(CharacterSkill).filter(
            CharacterSkill.character_id == char.id
        ).delete()
        for s in skills:
            db.add(
                CharacterSkill(
                    character_id=char.id,
                    skill_name=s["name"],
                    level=s.get("level", 0),
                    xp=s.get("xp", 0.0),
                )
            )
        db.flush()
        return char

    def leaderboard_by_kills(
        self, db: Session, season_id: int | None = None, limit: int = 10
    ) -> list[Character]:
        q = db.query(Character).filter(Character.is_alive == True)
        if season_id:
            q = q.filter(Character.season_id == season_id)
        return (
            q.order_by(Character.zombie_kills.desc()).limit(limit).all()
        )

    def leaderboard_by_hours(
        self, db: Session, season_id: int | None = None, limit: int = 10
    ) -> list[Character]:
        q = db.query(Character).filter(Character.is_alive == True)
        if season_id:
            q = q.filter(Character.season_id == season_id)
        return (
            q.order_by(Character.survival_hours.desc()).limit(limit).all()
        )


class PlayerStatsRepository:
    def add_coins(
        self, db: Session, user_id: int, amount: int
    ) -> PlayerStats | None:
        stats = (
            db.query(PlayerStats)
            .filter(PlayerStats.user_id == user_id)
            .first()
        )
        if stats:
            stats.coins += amount
            stats.updated_at = datetime.utcnow()
            db.flush()
        return stats

    def add_kills(
        self, db: Session, user_id: int, kills: int
    ) -> PlayerStats | None:
        stats = (
            db.query(PlayerStats)
            .filter(PlayerStats.user_id == user_id)
            .first()
        )
        if stats:
            stats.total_zombie_kills += kills
            stats.updated_at = datetime.utcnow()
            db.flush()
        return stats
