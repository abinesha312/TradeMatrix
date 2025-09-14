from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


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


class TicketBase(BaseModel):
	title: str
	description: str | None = None
	issue_type: str | None = None
	priority: str | None = None
	assigned_owner: str | None = None


class TicketCreate(TicketBase):
	pass


class TicketUpdate(BaseModel):
	title: str | None = None
	description: str | None = None
	status: TicketStatus | None = None
	assigned_owner: str | None = None
	resolution_notes: str | None = None


class TicketOut(TicketBase):
	id: int
	status: TicketStatus
	resolution_method: ResolutionMethod
	ai_resolved: bool
	approved: bool
	created_at: datetime
	updated_at: datetime
	resolved_at: datetime | None = None
	resolution_notes: str | None = None

	class Config:
		from_attributes = True

