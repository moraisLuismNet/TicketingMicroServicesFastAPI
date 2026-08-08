import asyncio
import logging
import os
import tempfile
from typing import Optional

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.clients.audit_logs_client import AuditLogsServiceClient
from src.clients.notifications_client import NotificationsServiceClient
from src.clients.users_client import UsersServiceClient
from src.core.config.database import AsyncSessionLocal
from src.core.helpers.model_utils import iso, model_to_dict
from src.domain.enums import TicketStatus
from src.domain.models.ticket import Ticket
from src.domain.models.ticket_attachment import TicketAttachment
from src.domain.repositories.ticket_attachment_repository import (
    TicketAttachmentRepository,
)
from src.domain.repositories.ticket_repository import TicketRepository
from src.services.cloudinary_service import CloudinaryService

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 5 * 1024 * 1024


class TicketService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = TicketRepository(db)
        self.attachment_repository = TicketAttachmentRepository(db)
        self.cloudinary_service = CloudinaryService()
        self.users_client = UsersServiceClient()
        self.notifications_client = NotificationsServiceClient()
        self.audit_logs_client = AuditLogsServiceClient()

    async def create_ticket(self, request, user_id: int) -> dict:
        ticket = Ticket(
            title=request.title,
            description=request.description,
            priority=int(request.priority),
            status=int(TicketStatus.Open),
            creatorId=user_id,
        )

        saved_ticket = await self.repository.add(ticket)
        self._fire(
            self._log_audit(
                user_id, "Create", "Ticket", saved_ticket.id, None, saved_ticket
            )
        )
        self._fire(self._send_ticket_notifications(saved_ticket.id, user_id))

        return self._raw_ticket(saved_ticket)

    async def get_all_tickets(self, page: int = 1, page_size: int = 10) -> dict:
        tickets, total = await self.repository.get_all(page, page_size)
        users = await self._fetch_users_for_tickets(tickets)
        return {"data": [self.map_ticket(t, users) for t in tickets], "total": total}

    async def get_my_tickets(
        self, user_id: int, page: int = 1, page_size: int = 10
    ) -> dict:
        tickets, total = await self.repository.get_my(user_id, page, page_size)
        users = await self._fetch_users_for_tickets(tickets)
        return {"data": [self.map_ticket(t, users) for t in tickets], "total": total}

    async def get_ticket_by_id(self, ticket_id: int) -> Optional[dict]:
        ticket = await self.repository.get_by_id(ticket_id)
        if not ticket:
            return None
        users = await self._fetch_users_for_tickets([ticket])
        return self.map_ticket(ticket, users)

    async def update_ticket(self, ticket_id: int, request) -> dict:
        ticket = await self.repository.get_by_id_basic(ticket_id)
        if not ticket:
            raise Exception("Ticket not found")

        if request.title is not None:
            ticket.title = request.title
        if request.description is not None:
            ticket.description = request.description
        if request.priority is not None:
            ticket.priority = int(request.priority)
        if request.status is not None:
            ticket.status = int(request.status)

        old_values = model_to_dict(ticket)
        updated_ticket = await self.repository.add(ticket)
        self._fire(
            self._log_audit(
                updated_ticket.creatorId,
                "Update",
                "Ticket",
                updated_ticket.id,
                old_values,
                updated_ticket,
            )
        )

        if request.status is not None and int(request.status) == int(
            TicketStatus.Closed
        ):
            self._fire(self._notify_ticket_closed(updated_ticket.id))

        return self._raw_ticket(updated_ticket)

    async def update_status(self, ticket_id: int, status) -> dict:
        ticket = await self.repository.get_by_id_basic(ticket_id)
        if not ticket:
            raise Exception("Ticket not found")

        old_status = ticket.status
        old_values = model_to_dict(ticket)
        ticket.status = int(status)
        updated_ticket = await self.repository.add(ticket)
        self._fire(
            self._log_audit(
                updated_ticket.creatorId,
                "UpdateStatus",
                "Ticket",
                updated_ticket.id,
                old_values,
                updated_ticket,
            )
        )

        if int(status) == int(TicketStatus.Closed) and old_status != int(
            TicketStatus.Closed
        ):
            self._fire(self._notify_ticket_closed(updated_ticket.id))

        return self._raw_ticket(updated_ticket)

    async def assign_ticket(self, ticket_id: int, agent_id: int) -> dict:
        ticket = await self.repository.get_by_id_basic(ticket_id)
        if not ticket:
            raise Exception("Ticket not found")

        old_values = model_to_dict(ticket)
        ticket.assignedAgentId = agent_id
        ticket.status = int(TicketStatus.InProgress)
        updated_ticket = await self.repository.add(ticket)
        self._fire(
            self._log_audit(
                agent_id,
                "Assign",
                "Ticket",
                updated_ticket.id,
                old_values,
                updated_ticket,
            )
        )
        self._fire(
            self._send_ticket_assigned_notification(updated_ticket.id, agent_id)
        )

        return self._raw_ticket(updated_ticket)

    async def delete_ticket(self, ticket_id: int) -> None:
        ticket = await self.repository.get_by_id_basic(ticket_id)
        if not ticket:
            raise Exception("Ticket not found")

        await self.db.execute(
            delete(TicketAttachment).where(TicketAttachment.ticketId == ticket_id)
        )
        await self.db.execute(delete(Ticket).where(Ticket.id == ticket_id))
        await self.db.flush()
        self._fire(
            self._log_audit(0, "Delete", "Ticket", ticket_id, ticket, None)
        )

    async def get_attachment(self, ticket_id: int, attachment_id: int) -> dict:
        attachment = await self.attachment_repository.get_by_ticket_and_id(
            ticket_id, attachment_id
        )
        if not attachment:
            raise Exception("Attachment not found for this ticket")

        result = self._map_attachment(attachment)
        try:
            uploader = await self.users_client.get_user(attachment.uploaderId)
            result["uploader"] = uploader
        except Exception:
            pass
        return result

    async def upload_attachment(
        self, ticket_id: int, uploader_id: int, file
    ) -> dict:
        ticket = await self.repository.get_by_id_basic(ticket_id)
        if not ticket:
            raise Exception("Ticket not found")

        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise Exception("File size exceeds 5MB limit")
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".tmp") as tmp:
                tmp.write(content)
                temp_path = tmp.name

            file_url = await asyncio.to_thread(
                self.cloudinary_service.upload_image, temp_path
            )
        except Exception:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
            raise Exception("Failed to upload image to Cloudinary")

        attachment = TicketAttachment(
            fileName=file.filename,
            filePath=file_url,
            contentType=file.content_type or "application/octet-stream",
            size=len(content),
            ticketId=ticket_id,
            uploaderId=uploader_id,
        )

        saved_attachment = await self.attachment_repository.add(attachment)
        self._fire(
            self._log_audit(
                uploader_id,
                "UploadAttachment",
                "Ticket",
                ticket_id,
                None,
                saved_attachment,
            )
        )

        return self._map_attachment(saved_attachment)

    def map_ticket(self, ticket: Ticket, users: dict) -> dict:
        creator = users.get(ticket.creatorId) if ticket.creatorId in users else None
        assigned_agent = (
            users.get(ticket.assignedAgentId) if ticket.assignedAgentId else None
        )
        attachments = ticket.attachments if "attachments" in ticket.__dict__ else []

        mapped_attachments = []
        for a in attachments or []:
            item = self._map_attachment(a)
            uploader = users.get(a.uploaderId) if a.uploaderId in users else None
            item["uploaderName"] = uploader["fullName"] if uploader else "Unknown"
            if uploader:
                item["uploader"] = uploader
            mapped_attachments.append(item)

        return {
            "id": ticket.id,
            "createdAt": iso(ticket.createdAt),
            "updatedAt": iso(ticket.updatedAt),
            "title": ticket.title,
            "description": ticket.description,
            "priority": ticket.priority,
            "status": ticket.status,
            "creatorId": ticket.creatorId,
            "assignedAgentId": ticket.assignedAgentId,
            "creatorName": creator["fullName"] if creator else "Unknown",
            "creatorEmail": creator["email"] if creator else None,
            "assignedAgentName": assigned_agent["fullName"] if assigned_agent else None,
            "assignedAgentEmail": assigned_agent["email"] if assigned_agent else None,
            "attachments": mapped_attachments,
        }

    @staticmethod
    def _map_attachment(attachment) -> dict:
        return {
            "id": attachment.id,
            "createdAt": iso(attachment.createdAt),
            "updatedAt": iso(attachment.updatedAt),
            "fileName": attachment.fileName,
            "filePath": attachment.filePath,
            "contentType": attachment.contentType,
            "size": attachment.size,
            "ticketId": attachment.ticketId,
            "uploaderId": attachment.uploaderId,
        }

    @staticmethod
    def _raw_ticket(ticket: Ticket) -> dict:
        return {
            "id": ticket.id,
            "createdAt": iso(ticket.createdAt),
            "updatedAt": iso(ticket.updatedAt),
            "title": ticket.title,
            "description": ticket.description,
            "priority": ticket.priority,
            "status": ticket.status,
            "creatorId": ticket.creatorId,
            "assignedAgentId": ticket.assignedAgentId,
        }

    async def _fetch_users_for_tickets(self, tickets) -> dict:
        user_ids = set()
        for ticket in tickets:
            user_ids.add(ticket.creatorId)
            if ticket.assignedAgentId:
                user_ids.add(ticket.assignedAgentId)
            for a in ticket.attachments or []:
                user_ids.add(a.uploaderId)
        if not user_ids:
            return {}
        try:
            users = await self.users_client.get_users_batch(list(user_ids))
            return {u["id"]: u for u in users}
        except Exception:
            logger.exception("Failed to fetch users for tickets")
            return {}

    def _fire(self, coro) -> None:
        task = asyncio.create_task(coro)
        task.add_done_callback(self._on_task_done)

    @staticmethod
    def _on_task_done(task) -> None:
        if not task.cancelled():
            exc = task.exception()
            if exc:
                logger.error("Background task failed: %s", exc)

    async def _log_audit(
        self, user_id, action, entity, record_id, old_values, new_values
    ) -> None:
        try:
            await self.audit_logs_client.log(
                user_id, action, entity, record_id, old_values, new_values
            )
        except Exception:
            logger.exception(
                "Failed to write audit log for %s %s", entity, record_id
            )

    async def _send_ticket_notifications(self, ticket_id: int, creator_id: int) -> None:
        try:
            async with AsyncSessionLocal() as session:
                ticket = await TicketRepository(session).get_by_id(ticket_id)
                if not ticket:
                    return
                creator = await self.users_client.get_user(creator_id)

                if creator:
                    subject = "Ticket Created"
                    message = (
                        f"Your ticket '{ticket.title}' has been created "
                        f"successfully. Ticket ID: {ticket.id}"
                    )
                    await self.notifications_client.notify(
                        creator_id,
                        subject,
                        message,
                        True,
                        {
                            "to": creator["email"],
                            "name": creator["fullName"],
                            "subject": subject,
                            "html": f"<p>{message}</p>",
                        },
                    )

                agents = await self.users_client.get_agents()
                for agent in agents:
                    subject = "New Ticket Created"
                    message = (
                        f"A new ticket '{ticket.title}' has been created and is "
                        f"awaiting assignment. Ticket ID: {ticket.id}"
                    )
                    await self.notifications_client.notify(
                        agent["id"],
                        subject,
                        message,
                        True,
                        {
                            "to": agent["email"],
                            "name": agent["fullName"],
                            "subject": subject,
                            "html": f"<p>{message}</p>",
                        },
                    )
        except Exception:
            logger.exception("Failed to send ticket notifications")

    async def _notify_ticket_closed(self, ticket_id: int) -> None:
        try:
            async with AsyncSessionLocal() as session:
                ticket = await TicketRepository(session).get_by_id(ticket_id)
                if not ticket:
                    return
                creator = await self.users_client.get_user(ticket.creatorId)
                if not creator:
                    return
                subject = "Ticket Closed"
                message = (
                    f"Your ticket '{ticket.title}' (ID: {ticket.id}) has been "
                    f"marked as Closed."
                )
                await self.notifications_client.notify(
                    ticket.creatorId,
                    subject,
                    message,
                    True,
                    {
                        "to": creator["email"],
                        "name": creator["fullName"],
                        "subject": subject,
                        "html": f"<p>{message}</p>",
                    },
                )
        except Exception:
            logger.exception("Failed to send ticket closure notification")

    async def _send_ticket_assigned_notification(
        self, ticket_id: int, agent_id: int
    ) -> None:
        try:
            async with AsyncSessionLocal() as session:
                ticket = await TicketRepository(session).get_by_id(ticket_id)
                if not ticket:
                    return
                creator = await self.users_client.get_user(ticket.creatorId)
                agent = await self.users_client.get_user(agent_id)
                if not creator or not agent:
                    return
                subject = "Ticket Assigned"
                message = (
                    f"Your ticket '{ticket.title}' (ID: {ticket.id}) has been "
                    f"assigned to agent {agent['fullName']}."
                )
                await self.notifications_client.notify(
                    ticket.creatorId,
                    subject,
                    message,
                    True,
                    {
                        "to": creator["email"],
                        "name": creator["fullName"],
                        "subject": subject,
                        "html": f"<p>{message}</p>",
                    },
                )
        except Exception:
            logger.exception("Failed to send ticket assignment notification")
