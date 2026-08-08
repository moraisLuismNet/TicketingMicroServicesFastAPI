from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.ticket_attachment import TicketAttachment
from src.domain.repositories.base_repository import BaseRepository


class TicketAttachmentRepository(BaseRepository):
    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def get_by_ticket_and_id(
        self, ticket_id: int, attachment_id: int
    ) -> Optional[TicketAttachment]:
        result = await self.db.execute(
            select(TicketAttachment).where(
                TicketAttachment.id == attachment_id,
                TicketAttachment.ticketId == ticket_id,
            )
        )
        return result.scalar_one_or_none()
