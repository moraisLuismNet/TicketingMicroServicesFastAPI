from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.schemas.ticket_schemas import (
    AssignTicketRequest,
    CreateTicketRequest,
    UpdateTicketRequest,
    UpdateTicketStatusRequest,
)
from src.services.ticket_service import TicketService


class TicketController:
    async def create(self, request: CreateTicketRequest, user: dict, db: AsyncSession):
        service = TicketService(db)
        try:
            return await service.create_ticket(request, user["id"])
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def get_all(self, page: int, page_size: int, db: AsyncSession):
        service = TicketService(db)
        try:
            return await service.get_all_tickets(page, page_size)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def get_my(
        self, page: int, page_size: int, user: dict, db: AsyncSession
    ):
        service = TicketService(db)
        try:
            return await service.get_my_tickets(user["id"], page, page_size)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def get_by_id(self, ticket_id: int, db: AsyncSession):
        service = TicketService(db)
        try:
            result = await service.get_ticket_by_id(ticket_id)
            if not result:
                raise HTTPException(status_code=404, detail="Ticket not found")
            return result
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def update(
        self, ticket_id: int, request: UpdateTicketRequest, db: AsyncSession
    ):
        service = TicketService(db)
        try:
            return await service.update_ticket(ticket_id, request)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def update_status(
        self, ticket_id: int, request: UpdateTicketStatusRequest, db: AsyncSession
    ):
        service = TicketService(db)
        try:
            return await service.update_status(ticket_id, request.status)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def assign(
        self, ticket_id: int, request: AssignTicketRequest, db: AsyncSession
    ):
        service = TicketService(db)
        try:
            return await service.assign_ticket(ticket_id, request.agentId)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def delete(self, ticket_id: int, db: AsyncSession):
        service = TicketService(db)
        try:
            await service.delete_ticket(ticket_id)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def get_attachment(
        self, ticket_id: int, attachment_id: int, db: AsyncSession
    ):
        service = TicketService(db)
        try:
            return await service.get_attachment(ticket_id, attachment_id)
        except Exception as e:
            raise HTTPException(status_code=404, detail=str(e))

    async def upload_attachment(
        self, ticket_id: int, user: dict, file, db: AsyncSession
    ):
        service = TicketService(db)
        try:
            return await service.upload_attachment(ticket_id, user["id"], file)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
