from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from typing import Optional, List
import models
import schemas

# User CRUD operations
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate, hashed_password: str):
    db_user = models.User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Ticket CRUD operations
def get_ticket(db: Session, ticket_id: int):
    return db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()

def get_tickets(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    resolution_type: Optional[str] = None
):
    query = db.query(models.Ticket)
    
    if status:
        query = query.filter(models.Ticket.status == status)
    if priority:
        query = query.filter(models.Ticket.priority == priority)
    if resolution_type:
        query = query.filter(models.Ticket.resolution_type == resolution_type)
    
    return query.order_by(desc(models.Ticket.created_at)).offset(skip).limit(limit).all()

def create_ticket(db: Session, ticket: schemas.TicketCreate, user_id: int):
    db_ticket = models.Ticket(
        title=ticket.title,
        description=ticket.description,
        issue_type=ticket.issue_type,
        priority=ticket.priority,
        status="open",
        created_by_id=user_id
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

def update_ticket(db: Session, ticket_id: int, ticket_update: schemas.TicketUpdate):
    db_ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not db_ticket:
        return None
    
    update_data = ticket_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_ticket, field, value)
    
    db_ticket.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

def update_ticket_resolution(
    db: Session,
    ticket_id: int,
    resolution_type: str,
    resolution_details: str,
    status: str,
    resolved_by_id: Optional[int] = None,
    ai_confidence: Optional[float] = None
):
    db_ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not db_ticket:
        return None
    
    db_ticket.resolution_type = resolution_type
    db_ticket.resolution_details = resolution_details
    db_ticket.status = status
    db_ticket.resolution_time = datetime.utcnow()
    
    if resolved_by_id:
        db_ticket.resolved_by_id = resolved_by_id
    if ai_confidence:
        db_ticket.ai_confidence_score = ai_confidence
    
    if resolution_type == "AI":
        db_ticket.ai_attempts += 1
    
    if status == "resolved":
        db_ticket.closed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

def approve_ticket(db: Session, ticket_id: int, approver_id: int):
    db_ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not db_ticket:
        return None
    
    db_ticket.status = "resolved"
    db_ticket.approved_by_id = approver_id
    db_ticket.closed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

# Comment CRUD operations
def create_comment(db: Session, ticket_id: int, user_id: int, content: str):
    db_comment = models.Comment(
        ticket_id=ticket_id,
        user_id=user_id,
        content=content
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment

def get_ticket_comments(db: Session, ticket_id: int):
    return db.query(models.Comment).filter(
        models.Comment.ticket_id == ticket_id
    ).order_by(models.Comment.created_at).all()

# Analytics operations
def get_analytics_summary(db: Session) -> schemas.AnalyticsSummary:
    total_tickets = db.query(models.Ticket).count()
    open_tickets = db.query(models.Ticket).filter(models.Ticket.status == "open").count()
    resolved_tickets = db.query(models.Ticket).filter(models.Ticket.status == "resolved").count()
    escalated_tickets = db.query(models.Ticket).filter(models.Ticket.status == "escalated").count()
    
    ai_resolved = db.query(models.Ticket).filter(
        models.Ticket.resolution_type == "AI",
        models.Ticket.status == "resolved"
    ).count()
    
    human_resolved = db.query(models.Ticket).filter(
        models.Ticket.resolution_type == "human",
        models.Ticket.status == "resolved"
    ).count()
    
    pending_approval = db.query(models.Ticket).filter(
        models.Ticket.status == "pending_approval"
    ).count()
    
    # Calculate average resolution time
    resolved_with_time = db.query(models.Ticket).filter(
        models.Ticket.status == "resolved",
        models.Ticket.resolution_time.isnot(None),
        models.Ticket.created_at.isnot(None)
    ).all()
    
    if resolved_with_time:
        total_hours = sum(
            (ticket.resolution_time - ticket.created_at).total_seconds() / 3600
            for ticket in resolved_with_time
        )
        avg_resolution_time_hours = total_hours / len(resolved_with_time)
    else:
        avg_resolution_time_hours = 0
    
    # Calculate rates
    ai_success_rate = (ai_resolved / total_tickets * 100) if total_tickets > 0 else 0
    escalation_rate = (escalated_tickets / total_tickets * 100) if total_tickets > 0 else 0
    
    return schemas.AnalyticsSummary(
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        resolved_tickets=resolved_tickets,
        escalated_tickets=escalated_tickets,
        ai_resolved=ai_resolved,
        human_resolved=human_resolved,
        pending_approval=pending_approval,
        avg_resolution_time_hours=avg_resolution_time_hours,
        ai_success_rate=ai_success_rate,
        escalation_rate=escalation_rate
    )

def get_ticket_trends(db: Session, days: int = 30) -> List[schemas.TrendData]:
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    trends = []
    current_date = start_date
    
    while current_date <= end_date:
        next_date = current_date + timedelta(days=1)
        
        tickets_created = db.query(models.Ticket).filter(
            models.Ticket.created_at >= current_date,
            models.Ticket.created_at < next_date
        ).count()
        
        tickets_resolved = db.query(models.Ticket).filter(
            models.Ticket.resolution_time >= current_date,
            models.Ticket.resolution_time < next_date,
            models.Ticket.status == "resolved"
        ).count()
        
        ai_resolutions = db.query(models.Ticket).filter(
            models.Ticket.resolution_time >= current_date,
            models.Ticket.resolution_time < next_date,
            models.Ticket.resolution_type == "AI",
            models.Ticket.status == "resolved"
        ).count()
        
        human_resolutions = db.query(models.Ticket).filter(
            models.Ticket.resolution_time >= current_date,
            models.Ticket.resolution_time < next_date,
            models.Ticket.resolution_type == "human",
            models.Ticket.status == "resolved"
        ).count()
        
        trends.append(schemas.TrendData(
            date=current_date,
            tickets_created=tickets_created,
            tickets_resolved=tickets_resolved,
            ai_resolutions=ai_resolutions,
            human_resolutions=human_resolutions
        ))
        
        current_date = next_date
    
    return trends

def get_ai_effectiveness_metrics(db: Session) -> dict:
    total_ai_attempts = db.query(func.sum(models.Ticket.ai_attempts)).scalar() or 0
    
    successful_resolutions = db.query(models.Ticket).filter(
        models.Ticket.resolution_type == "AI",
        models.Ticket.status == "resolved"
    ).count()
    
    failed_resolutions = db.query(models.Ticket).filter(
        models.Ticket.resolution_type == "pending_human",
        models.Ticket.ai_attempts > 0
    ).count()
    
    avg_confidence = db.query(func.avg(models.Ticket.ai_confidence_score)).filter(
        models.Ticket.ai_confidence_score.isnot(None)
    ).scalar() or 0
    
    # Get common failure reasons
    failure_reasons = db.query(
        models.Ticket.escalation_reason,
        func.count(models.Ticket.id).label('count')
    ).filter(
        models.Ticket.escalation_reason.isnot(None)
    ).group_by(
        models.Ticket.escalation_reason
    ).order_by(
        desc('count')
    ).limit(5).all()
    
    success_rate = (successful_resolutions / (successful_resolutions + failed_resolutions) * 100) \
        if (successful_resolutions + failed_resolutions) > 0 else 0
    
    return {
        "total_ai_attempts": total_ai_attempts,
        "successful_resolutions": successful_resolutions,
        "failed_resolutions": failed_resolutions,
        "success_rate": success_rate,
        "avg_confidence_score": avg_confidence,
        "common_failure_reasons": [
            {"reason": reason, "count": count} for reason, count in failure_reasons
        ]
    }