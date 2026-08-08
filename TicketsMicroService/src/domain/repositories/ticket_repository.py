from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.models.ticket import Ticket
from src.domain.repositories.base_repository import BaseRepository


class TicketRepository(BaseRepository):
    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def get_by_id(self, ticket_id: int) -> Optional[Ticket]:
        result = await self.db.execute(
            select(Ticket)
            .where(Ticket.id == ticket_id)
            .options(selectinload(Ticket.attachments))
        )
        return result.scalar_one_or_none()

    async def get_by_id_basic(self, ticket_id: int) -> Optional[Ticket]:
        return await super().get_by_id(Ticket, ticket_id)

    async def get_all(self, page: int, page_size: int):
        stmt = (
            select(Ticket)
            .options(selectinload(Ticket.attachments))
            .order_by(Ticket.createdAt.desc())
            .limit(page_size)
            .offset((page - 1) * page_size)
        )
        result = await self.db.execute(stmt)
        tickets = list(result.scalars().all())
        count_result = await self.db.execute(select(func.count()).select_from(Ticket))
        total = count_result.scalar_one()
        return tickets, total

    async def get_my(self, user_id: int, page: int, page_size: int):
        filter_ = or_(Ticket.creatorId == user_id, Ticket.assignedAgentId == user_id)
        stmt = (
            select(Ticket)
            .where(filter_)
            .options(selectinload(Ticket.attachments))
            .order_by(Ticket.createdAt.desc())
            .limit(page_size)
            .offset((page - 1) * page_size)
        )
        result = await self.db.execute(stmt)
        tickets = list(result.scalars().all())
        count_result = await self.db.execute(
            select(func.count()).select_from(Ticket).where(filter_)
        )
        total = count_result.scalar_one()
        return tickets, total
