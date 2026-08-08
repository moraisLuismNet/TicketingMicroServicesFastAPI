from typing import Optional

from pydantic import BaseModel

from src.domain.enums import TicketPriority, TicketStatus


class CreateTicketRequest(BaseModel):
    title: str
    description: str
    priority: TicketPriority = TicketPriority.Medium


class UpdateTicketRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[TicketPriority] = None
    status: Optional[TicketStatus] = None


class UpdateTicketStatusRequest(BaseModel):
    status: TicketStatus


class AssignTicketRequest(BaseModel):
    agentId: int
