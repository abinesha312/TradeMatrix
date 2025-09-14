from datetime import datetime, timedelta
from typing import Dict, Any

from fastapi import APIRouter, Depends
from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.ticket import Ticket, TicketStatus, ResolutionMethod
from ..services.db import get_db


router = APIRouter()


@router.get("/kpis")
async def kpis(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
	# Total counts
	total = (await db.execute(select(func.count()).select_from(Ticket))).scalar_one()
	open_count = (
		await db.execute(select(func.count()).select_from(Ticket).where(Ticket.status == TicketStatus.OPEN))
	).scalar_one()
	resolved_count = (
		await db.execute(select(func.count()).select_from(Ticket).where(Ticket.status == TicketStatus.RESOLVED))
	).scalar_one()
	pending_count = (
		await db.execute(select(func.count()).select_from(Ticket).where(Ticket.status == TicketStatus.PENDING_APPROVAL))
	).scalar_one()

	# AI vs Human
	ai_resolved = (
		await db.execute(select(func.count()).select_from(Ticket).where(Ticket.resolution_method == ResolutionMethod.AI))
	).scalar_one()
	human_resolved = (
		await db.execute(select(func.count()).select_from(Ticket).where(Ticket.resolution_method == ResolutionMethod.HUMAN))
	).scalar_one()

	# Average resolution time (in hours) for resolved tickets with resolved_at
	avg_res_time = (
		await db.execute(
			select(func.avg(func.extract("epoch", Ticket.resolved_at - Ticket.created_at) / 3600.0)).where(
				Ticket.resolved_at.is_not(None)
			)
		)
	).scalar_one()

	# Last 14 days volume trend
	start = datetime.utcnow().date() - timedelta(days=13)
	trend_rows = (
		await db.execute(
			select(func.date(Ticket.created_at).label("day"), func.count())
			.where(Ticket.created_at >= start)
			.group_by(func.date(Ticket.created_at))
			.order_by(func.date(Ticket.created_at))
		)
	).all()
	trend = [{"day": str(day), "count": count} for day, count in trend_rows]

	return {
		"total": total,
		"open": open_count,
		"resolved": resolved_count,
		"pending_approval": pending_count,
		"ai_resolved": ai_resolved,
		"human_resolved": human_resolved,
		"avg_resolution_hours": float(avg_res_time) if avg_res_time is not None else None,
		"volume_trend": trend,
	}

