import asyncio
import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.clients.audit_logs_client import AuditLogsClient
from src.core.helpers.model_utils import iso, model_to_dict
from src.domain.enums import UserRole
from src.domain.models.user import User
from src.domain.repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = UserRepository(db)
        self.audit_logs_client = AuditLogsClient()

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        return await self.repository.get_by_id(user_id)

    async def get_users_by_ids(self, user_ids: list[int]) -> list[User]:
        return await self.repository.get_by_ids(user_ids)

    async def get_all_users(
        self,
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None,
    ) -> list[User]:
        return await self.repository.get_all(role, is_active)

    async def update_user(self, user_id: int, request) -> User:
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise Exception("User not found")

        old_values = model_to_dict(user)

        if request.username is not None:
            user.username = request.username
        if request.email is not None:
            user.email = request.email
        if request.fullName is not None:
            user.fullName = request.fullName
        if request.role is not None:
            user.role = int(request.role)

        result = user
        await self.repository.add(result)
        self._fire(
            self._log_audit(user_id, "Update", "User", user_id, old_values, result)
        )
        return result

    async def _log_audit(self, user_id, action, entity, record_id, old_values, new_values) -> None:
        try:
            await self.audit_logs_client.log(
                user_id, action, entity, record_id, old_values, new_values
            )
        except Exception:
            logger.exception("Failed to send audit log for user %s", user_id)

    def _fire(self, coro) -> None:
        task = asyncio.create_task(coro)
        task.add_done_callback(self._on_task_done)

    @staticmethod
    def _on_task_done(task) -> None:
        if not task.cancelled():
            exc = task.exception()
            if exc:
                logger.error("Background task failed: %s", exc)

    @staticmethod
    def to_response(user: User) -> dict:
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "fullName": user.fullName,
            "role": int(user.role),
            "isActive": user.isActive,
            "createdAt": iso(user.createdAt),
            "updatedAt": iso(user.updatedAt),
        }
