"""Serviço de gerenciamento de jogadores e personagens."""

import logging

from zmanager.app.infrastructure.database.repositories import (
    UserRepository,
)

log = logging.getLogger(__name__)

_user_repo = UserRepository()


class PlayerService:
    """Administra usuários: listagem, banimento, permissões."""

    def list_players(self) -> list[dict]:
        from zmanager.database import get_db

        with get_db() as db:
            users = _user_repo.list_all(db)
            return [
                {
                    "id": u.id,
                    "steam_id": u.steam_id,
                    "username": u.username,
                    "role": u.role,
                    "is_banned": u.is_banned,
                    "ban_reason": u.ban_reason,
                    "created_at": u.created_at.isoformat()
                    if u.created_at
                    else None,
                }
                for u in users
            ]

    def ban_player(
        self, steam_id: str, reason: str | None = None
    ) -> dict | None:
        from zmanager.database import get_db

        with get_db() as db:
            user = _user_repo.ban(db, steam_id, reason)
            if not user:
                return None
            log.info("Jogador banido: %s — %s", steam_id, reason)
            return {
                "steam_id": user.steam_id,
                "username": user.username,
                "is_banned": user.is_banned,
                "ban_reason": user.ban_reason,
            }

    def unban_player(self, steam_id: str) -> dict | None:
        from zmanager.database import get_db

        with get_db() as db:
            user = _user_repo.unban(db, steam_id)
            if not user:
                return None
            log.info("Ban removido: %s", steam_id)
            return {
                "steam_id": user.steam_id,
                "username": user.username,
                "is_banned": user.is_banned,
            }
