from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers.ticket_controller import TicketController
from src.api.dependencies.auth import get_current_user, require_roles
from src.api.dependencies.database import get_db
from src.domain.enums import UserRole
from src.domain.schemas.ticket_schemas import (
    AssignTicketRequest,
    CreateTicketRequest,
    UpdateTicketRequest,
    UpdateTicketStatusRequest,
)

router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/my")
async def get_my_tickets(
    page: int = Query(1),
    pageSize: int = Query(10),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await TicketController().get_my(page, pageSize, user, db)


@router.get("/{ticket_id}/attachments/{attachment_id}")
async def get_attachment(
    ticket_id: int,
    attachment_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await TicketController().get_attachment(ticket_id, attachment_id, db)


@router.post("/{ticket_id}/attachments", status_code=201)
async def upload_attachment(
    ticket_id: int,
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await TicketController().upload_attachment(ticket_id, user, file, db)


@router.post("", status_code=201)
async def create_ticket(
    request: CreateTicketRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await TicketController().create(request, user, db)


@router.get("")
async def get_all_tickets(
    page: int = Query(1),
    pageSize: int = Query(10),
    db: AsyncSession = Depends(get_db),
):
    return await TicketController().get_all(page, pageSize, db)


@router.get("/{ticket_id}")
async def get_ticket_by_id(ticket_id: int, db: AsyncSession = Depends(get_db)):
    return await TicketController().get_by_id(ticket_id, db)


@router.put("/{ticket_id}")
async def update_ticket(
    ticket_id: int,
    request: UpdateTicketRequest,
    db: AsyncSession = Depends(get_db),
):
    return await TicketController().update(ticket_id, request, db)


@router.delete(
    "/{ticket_id}",
    status_code=204,
    dependencies=[Depends(require_roles(UserRole.Admin))],
)
async def delete_ticket(ticket_id: int, db: AsyncSession = Depends(get_db)):
    await TicketController().delete(ticket_id, db)
    return Response(status_code=204)


@router.patch(
    "/{ticket_id}/status",
    dependencies=[Depends(require_roles(UserRole.Agent, UserRole.Admin))],
)
async def update_ticket_status(
    ticket_id: int,
    request: UpdateTicketStatusRequest,
    db: AsyncSession = Depends(get_db),
):
    return await TicketController().update_status(ticket_id, request, db)


@router.post(
    "/{ticket_id}/assign",
    dependencies=[Depends(require_roles(UserRole.Admin, UserRole.Agent))],
)
async def assign_ticket(
    ticket_id: int,
    request: AssignTicketRequest,
    db: AsyncSession = Depends(get_db),
):
    return await TicketController().assign(ticket_id, request, db)
