"""Configuração e sessão do banco de dados SQLAlchemy."""

import logging
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from zmanager import config

log = logging.getLogger(__name__)

_engine = None
_SessionLocal = None


def get_engine():
    global _engine
    if _engine is None:
        connect_args = {}
        if "sqlite" in config.DATABASE_URL:
            connect_args["check_same_thread"] = False
        _engine = create_engine(
            config.DATABASE_URL,
            connect_args=connect_args,
            echo=False,
        )
    return _engine


def get_session_factory():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())
    return _SessionLocal


def init_db() -> None:
    """Cria todas as tabelas no banco de dados."""
    from zmanager.app.infrastructure.database.models import Base
    Base.metadata.create_all(bind=get_engine())
    log.info("Banco de dados inicializado: %s", config.DATABASE_URL)


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """Context manager que fornece uma sessão do banco com commit/rollback automático."""
    db = get_session_factory()()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
