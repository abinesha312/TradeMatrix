from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.ticket import Ticket, TicketStatus, ResolutionMethod
from ..schemas.ticket import TicketCreate, TicketUpdate, TicketOut
from ..services.db import get_db
from ..services.ai_resolver import attempt_ai_resolution


router = APIRouter()


@router.post("/", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
async def create_ticket(payload: TicketCreate, db: AsyncSession = Depends(get_db)):
	new_ticket = Ticket(
		title=payload.title,
		description=payload.description,
		issue_type=payload.tissue_type,
		priority=payload.priority,
		assigned_owner=payload.assigned_owner,
		status=TicketStatus.OPEN,
		resolution_method=ResolutionMethod.NONE,
	)
	db.add(new_ticket)
	await db.commit()
	await db.refresh(new_ticket)
	return TicketOut.model_validate(new_ticket)


@router.get("/", response_model=List[TicketOut])
async def list_tickets(
	status_filter: Optional[TicketStatus] = Query(None),
	owner: Optional[str] = Query(None),
	skip: int = 0,
	limit: int = 50,
	db: AsyncSession = Depends(get_db),
):
	stmt = select(Ticket)
	if status_filter:
		stmt = stmt.where(Ticket.status == status_filter)
	if owner:
		stmt = stmt.where(Ticket.assigned_owner == owner)
	stmt = stmt.order_by(Ticket.created_at.desc()).offset(skip).limit(limit)
	rows = (await db.execute(stmt)).scalars().all()
	return [TicketOut.model_validate(row) for row in rows]


@router.get("/{ticket_id}", response_model=TicketOut)
async def get_ticket(ticket_id: int, db: AsyncSession = Depends(get_db)):
	row = await db.get(Ticket, ticket_id)
	if not row:
		raise HTTPException(status_code=404, detail="Ticket not found")
	return TicketOut.model_validate(row)


@router.patch("/{ticket_id}", response_model=TicketOut)
async def update_ticket(ticket_id: int, payload: TicketUpdate, db: AsyncSession = Depends(get_db)):
	row = await db.get(Ticket, ticket_id)
	if not row:
		raise HTTPException(status_code=404, detail="Ticket not found")
	data = payload.model_dump(exclude_unset=True)
	for key, value in data.items():
		setattr(row, key, value)
	row.updated_at = datetime.utcnow()
	await db.commit()
	await db.refresh(row)
	return TicketOut.model_validate(row)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(ticket_id: int, db: AsyncSession = Depends(get_db)):
	row = await db.get(Ticket, ticket_id)
	if not row:
		raise HTTPException(status_code=404, detail="Ticket not found")
	await db.delete(row)
	await db.commit()
	return None


@router.post("/{ticket_id}/resolve/ai", response_model=TicketOut)
async def resolve_with_ai(ticket_id: int, db: AsyncSession = Depends(get_db)):
	row = await db.get(Ticket, ticket_id)
	if not row:
		raise HTTPException(status_code=404, detail="Ticket not found")
	success, notes = await attempt_ai_resolution(row)
	if success:
		row.status = TicketStatus.RESOLVED
		row.resolution_method = ResolutionMethod.AI
		row.ai_resolved = True
		row.resolved_at = datetime.utcnow()
		row.resolution_notes = notes
		row.updated_at = datetime.utcnow()
		await db.commit()
		await db.refresh(row)
	return TicketOut.model_validate(row)


@router.post("/{ticket_id}/resolve/human", response_model=TicketOut)
async def resolve_with_human(ticket_id: int, db: AsyncSession = Depends(get_db)):
	row = await db.get(Ticket, ticket_id)
	if not row:
		raise HTTPException(status_code=404, detail="Ticket not found")
	row.status = TicketStatus.PENDING_APPROVAL
	row.resolution_method = ResolutionMethod.HUMAN
	row.ai_resolved = False
	row.resolved_at = datetime.utcnow()
	row.updated_at = datetime.utcnow()
	await db.commit()
	await db.refresh(row)
	return TicketOut.model_validate(row)

