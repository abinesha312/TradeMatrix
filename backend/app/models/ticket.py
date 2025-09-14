from datetime import datetime
from enum import Enum

from sqlalchemy.orm import Mapped, mapped_column, declarative_base
from sqlalchemy import String, Integer, DateTime, Enum as SAEnum, Boolean, ForeignKey


Base = declarative_base()


class TicketStatus(str, Enum):
	OPEN = "open"
	IN_PROGRESS = "in_progress"
	PENDING_APPROVAL = "pending_approval"
	RESOLVED = "resolved"
	CLOSED = "closed"


class ResolutionMethod(str, Enum):
	AI = "ai"
	HUMAN = "human"
	NONE = "none"


class Ticket(Base):
	__tablename__ = "tickets"

	id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
	title: Mapped[str] = mapped_column(String(255), nullable=False)
	description: Mapped[str] = mapped_column(String(4096), nullable=True)
	issue_type: Mapped[str] = mapped_column(String(100), nullable=True)
	priority: Mapped[str] = mapped_column(String(50), nullable=True)
	status: Mapped[TicketStatus] = mapped_column(SAEnum(TicketStatus), default=TicketStatus.OPEN, nullable=False)
	created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
	updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
	assigned_owner: Mapped[str] = mapped_column(String(100), nullable=True)
	resolution_method: Mapped[ResolutionMethod] = mapped_column(SAEnum(ResolutionMethod), default=ResolutionMethod.NONE, nullable=False)
	ai_resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
	approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
	resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
	resolution_notes: Mapped[str | None] = mapped_column(String(2048), nullable=True)

