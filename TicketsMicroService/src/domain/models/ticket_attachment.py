from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base

if TYPE_CHECKING:
    from src.domain.models.ticket import Ticket


class TicketAttachment(Base):
    __tablename__ = "ticket_attachments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    createdAt: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), name="createdAt"
    )
    updatedAt: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), name="updatedAt"
    )
    fileName: Mapped[str] = mapped_column(String(255))
    filePath: Mapped[str] = mapped_column(String(512))
    contentType: Mapped[str] = mapped_column(String(255))
    size: Mapped[int] = mapped_column(BigInteger)
    ticketId: Mapped[int] = mapped_column(Integer, ForeignKey("tickets.id"))
    uploaderId: Mapped[int] = mapped_column(Integer)

    ticket: Mapped["Ticket"] = relationship(back_populates="attachments")
