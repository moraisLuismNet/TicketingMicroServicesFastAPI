from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from src.core.config.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    createdAt: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), name="createdAt"
    )
    updatedAt: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), name="updatedAt"
    )
    entityName: Mapped[str] = mapped_column(String(255))
    action: Mapped[str] = mapped_column(String(255))
    recordId: Mapped[int] = mapped_column(Integer)
    oldValues: Mapped[str] = mapped_column(Text, default="")
    newValues: Mapped[str] = mapped_column(Text, default="")
    userId: Mapped[int] = mapped_column(Integer)
