from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.ticket import Ticket, TicketStatus, ResolutionMethod
from ..schemas.ticket import TicketOut
from ..services.db import get_db


router = APIRouter()


@router.post("/{ticket_id}/approve", response_model=TicketOut)
async def approve_ticket(ticket_id: int, db: AsyncSession = Depends(get_db)):
	row = await db.get(Ticket, ticket_id)
	if not row:
		raise HTTPException(status_code=404, detail="Ticket not found")
	if row.resolution_method != ResolutionMethod.HUMAN:
		raise HTTPException(status_code=400, detail="Only human-resolved tickets need approval")
	row.approved = True
	row.status = TicketStatus.RESOLVED
	row.updated_at = datetime.utcnow()
	await db.commit()
	await db.refresh(row)
	return TicketOut.model_validate(row)

