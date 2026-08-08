from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.notification import Notification
from src.domain.repositories.base_repository import BaseRepository


class NotificationRepository(BaseRepository):
    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def add(self, notification: Notification) -> Notification:
        return await super().add(notification)

    async def get_by_id(self, notification_id: int) -> Optional[Notification]:
        return await super().get_by_id(Notification, notification_id)

    async def get_by_user_and_id(
        self, user_id: int, notification_id: int
    ) -> Optional[Notification]:
        result = await self.db.execute(
            select(Notification).where(
                Notification.id == notification_id,
                Notification.userId == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_user(
        self, user_id: int, page: int, page_size: int
    ):
        filter_ = Notification.userId == user_id
        stmt = (
            select(Notification)
            .where(filter_)
            .order_by(Notification.createdAt.desc())
            .limit(page_size)
            .offset((page - 1) * page_size)
        )
        result = await self.db.execute(stmt)
        notifications = list(result.scalars().all())
        count_result = await self.db.execute(
            select(func.count()).select_from(Notification).where(filter_)
        )
        total = count_result.scalar_one()
        return notifications, total

    async def get_all(self, page: int, page_size: int):
        stmt = (
            select(Notification)
            .order_by(Notification.createdAt.desc())
            .limit(page_size)
            .offset((page - 1) * page_size)
        )
        result = await self.db.execute(stmt)
        notifications = list(result.scalars().all())
        count_result = await self.db.execute(
            select(func.count()).select_from(Notification)
        )
        total = count_result.scalar_one()
        return notifications, total
