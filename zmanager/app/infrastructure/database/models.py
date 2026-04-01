"""Modelos SQLAlchemy do banco de dados."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Season(Base):
    __tablename__ = "seasons"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=True)

    characters = relationship("Character", back_populates="season")
    soft_wipes = relationship("SoftWipe", back_populates="season")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    steam_id = Column(String(64), unique=True, nullable=False)
    username = Column(String(100), nullable=False)
    role = Column(String(20), default="PLAYER")
    is_banned = Column(Boolean, default=False)
    ban_reason = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    characters = relationship("Character", back_populates="user")
    stats = relationship(
        "PlayerStats", back_populates="user", uselist=False
    )


class Character(Base):
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    season_id = Column(Integer, ForeignKey("seasons.id"), nullable=True)
    steam_id = Column(String(64), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    is_alive = Column(Boolean, default=True)
    zombie_kills = Column(Integer, default=0)
    survival_hours = Column(Float, default=0.0)
    x = Column(Float, nullable=True)
    y = Column(Float, nullable=True)
    z = Column(Float, nullable=True)
    health = Column(Float, nullable=True)
    is_infected = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user = relationship("User", back_populates="characters")
    season = relationship("Season", back_populates="characters")
    skills = relationship(
        "CharacterSkill",
        back_populates="character",
        cascade="all, delete-orphan",
    )


class CharacterSkill(Base):
    __tablename__ = "character_skills"

    id = Column(Integer, primary_key=True)
    character_id = Column(Integer, ForeignKey("characters.id"))
    skill_name = Column(String(50), nullable=False)
    level = Column(Integer, default=0)
    xp = Column(Float, default=0.0)

    character = relationship("Character", back_populates="skills")


class PlayerStats(Base):
    __tablename__ = "player_stats"

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id"), unique=True, nullable=False
    )
    coins = Column(Integer, default=0)
    total_zombie_kills = Column(Integer, default=0)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user = relationship("User", back_populates="stats")


class SoftWipe(Base):
    __tablename__ = "soft_wipes"

    id = Column(Integer, primary_key=True)
    season_id = Column(Integer, ForeignKey("seasons.id"), nullable=True)
    region = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow)

    season = relationship("Season", back_populates="soft_wipes")
