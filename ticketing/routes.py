"""
API routes for the ticketing system
"""
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import selectinload
import uuid

from .database import get_db
from .auth import (
    get_current_active_user, authenticate_user, create_access_token,
    require_role, require_roles, get_password_hash
)
from .models import (
    User, Ticket, TicketComment, AIResolutionAttempt, TicketApproval,
    TicketStatus, TicketPriority, IssueType, UserRole, ResolutionMethod
)
from .schemas import (
    UserCreate, UserResponse, UserUpdate, LoginRequest, TokenResponse,
    TicketCreate, TicketResponse, TicketUpdate, TicketListResponse,
    CommentCreate, CommentResponse, TicketApprovalCreate, TicketApprovalResponse,
    AnalyticsOverview, AIResolutionRequest, TicketFilters, PaginationParams
)
from .ai_service import ai_service

# Create router
router = APIRouter()

# Authentication routes
@router.post("/auth/login", response_model=TokenResponse)
async def login(
    login_request: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Authenticate user and return access token"""
    user = await authenticate_user(db, login_request.username, login_request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=30 * 60,  # 30 minutes in seconds
        user=UserResponse.model_validate(user)
    )

@router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """Get current user information"""
    return UserResponse.model_validate(current_user)

# User management routes
@router.post("/users", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """Create a new user (Admin only)"""
    # Check if username or email already exists
    result = await db.execute(
        select(User).where(
            or_(User.username == user_data.username, User.email == user_data.email)
        )
    )
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    hashed_password = get_password_hash(user_data.password)
    user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hashed_password,
        role=user_data.role,
        is_active=user_data.is_active
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return UserResponse.model_validate(user)

@router.get("/users", response_model=List[UserResponse])
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.AGENT]))
):
    """List all users"""
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    users = result.scalars().all()
    return [UserResponse.model_validate(user) for user in users]

# Ticket routes
@router.post("/tickets", response_model=TicketResponse)
async def create_ticket(
    ticket_data: TicketCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new ticket"""
    # Generate ticket number
    ticket_number = f"TK-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    
    ticket = Ticket(
        ticket_number=ticket_number,
        title=ticket_data.title,
        description=ticket_data.description,
        issue_type=ticket_data.issue_type,
        priority=ticket_data.priority,
        status=TicketStatus.OPEN,
        created_by_id=current_user.id
    )
    
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    
    # Attempt AI resolution for new ticket
    try:
        await ai_service.attempt_resolution(db, ticket)
        await db.refresh(ticket)
    except Exception as e:
        # Don't fail ticket creation if AI resolution fails
        print(f"AI resolution failed for ticket {ticket.ticket_number}: {e}")
    
    # Load relationships for response
    result = await db.execute(
        select(Ticket)
        .options(selectinload(Ticket.created_by), selectinload(Ticket.assigned_to))
        .where(Ticket.id == ticket.id)
    )
    ticket_with_relations = result.scalar_one()
    
    return TicketResponse.model_validate(ticket_with_relations)

@router.get("/tickets", response_model=TicketListResponse)
async def list_tickets(
    pagination: PaginationParams = Depends(),
    filters: TicketFilters = Depends(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List tickets with filtering and pagination"""
    query = select(Ticket).options(
        selectinload(Ticket.created_by),
        selectinload(Ticket.assigned_to)
    )
    
    # Apply filters
    conditions = []
    
    if filters.status:
        conditions.append(Ticket.status.in_(filters.status))
    
    if filters.priority:
        conditions.append(Ticket.priority.in_(filters.priority))
    
    if filters.issue_type:
        conditions.append(Ticket.issue_type.in_(filters.issue_type))
    
    if filters.assigned_to_id:
        conditions.append(Ticket.assigned_to_id == filters.assigned_to_id)
    
    if filters.created_by_id:
        conditions.append(Ticket.created_by_id == filters.created_by_id)
    
    if filters.date_from:
        conditions.append(Ticket.created_at >= filters.date_from)
    
    if filters.date_to:
        conditions.append(Ticket.created_at <= filters.date_to)
    
    if filters.search:
        search_term = f"%{filters.search}%"
        conditions.append(
            or_(
                Ticket.title.ilike(search_term),
                Ticket.description.ilike(search_term),
                Ticket.ticket_number.ilike(search_term)
            )
        )
    
    # Non-admin users can only see their own tickets or tickets assigned to them
    if current_user.role not in [UserRole.ADMIN, UserRole.AGENT]:
        conditions.append(
            or_(
                Ticket.created_by_id == current_user.id,
                Ticket.assigned_to_id == current_user.id
            )
        )
    
    if conditions:
        query = query.where(and_(*conditions))
    
    # Get total count
    count_query = select(func.count(Ticket.id))
    if conditions:
        count_query = count_query.where(and_(*conditions))
    
    total_count = await db.scalar(count_query)
    
    # Apply pagination and ordering
    query = query.order_by(desc(Ticket.created_at))
    query = query.offset((pagination.page - 1) * pagination.page_size)
    query = query.limit(pagination.page_size)
    
    result = await db.execute(query)
    tickets = result.scalars().all()
    
    total_pages = (total_count + pagination.page_size - 1) // pagination.page_size
    
    return TicketListResponse(
        tickets=[TicketResponse.model_validate(ticket) for ticket in tickets],
        total_count=total_count,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific ticket by ID"""
    result = await db.execute(
        select(Ticket)
        .options(
            selectinload(Ticket.created_by),
            selectinload(Ticket.assigned_to),
            selectinload(Ticket.comments).selectinload(TicketComment.user)
        )
        .where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Check permissions
    if (current_user.role not in [UserRole.ADMIN, UserRole.AGENT] and 
        ticket.created_by_id != current_user.id and 
        ticket.assigned_to_id != current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized to view this ticket")
    
    return TicketResponse.model_validate(ticket)

@router.put("/tickets/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str,
    ticket_data: TicketUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a ticket"""
    result = await db.execute(
        select(Ticket)
        .options(selectinload(Ticket.created_by), selectinload(Ticket.assigned_to))
        .where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Check permissions
    can_update = (
        current_user.role in [UserRole.ADMIN, UserRole.AGENT] or
        ticket.created_by_id == current_user.id
    )
    
    if not can_update:
        raise HTTPException(status_code=403, detail="Not authorized to update this ticket")
    
    # Update fields
    update_data = ticket_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)
    
    # Set resolved timestamp if status changed to resolved
    if ticket_data.status in [TicketStatus.AI_RESOLVED, TicketStatus.HUMAN_RESOLVED]:
        if not ticket.resolved_at:
            ticket.resolved_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(ticket)
    
    return TicketResponse.model_validate(ticket)

# AI Resolution routes
@router.post("/tickets/{ticket_id}/ai-resolve")
async def trigger_ai_resolution(
    ticket_id: str,
    request: AIResolutionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.AGENT]))
):
    """Manually trigger AI resolution for a ticket"""
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if ticket.status in [TicketStatus.CLOSED, TicketStatus.AI_RESOLVED, TicketStatus.HUMAN_RESOLVED]:
        if not request.force_retry:
            raise HTTPException(status_code=400, detail="Ticket already resolved")
    
    resolution_result = await ai_service.attempt_resolution(db, ticket)
    await db.refresh(ticket)
    
    return {
        "ticket_id": ticket_id,
        "resolution_result": resolution_result,
        "new_status": ticket.status.value
    }

# Analytics routes
@router.get("/analytics/overview", response_model=AnalyticsOverview)
async def get_analytics_overview(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.AGENT]))
):
    """Get analytics overview"""
    # Basic counts
    total_tickets = await db.scalar(select(func.count(Ticket.id)))
    open_tickets = await db.scalar(
        select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.OPEN)
    )
    resolved_tickets = await db.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.status.in_([TicketStatus.AI_RESOLVED, TicketStatus.HUMAN_RESOLVED, TicketStatus.CLOSED])
        )
    )
    ai_resolved = await db.scalar(
        select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.AI_RESOLVED)
    )
    human_resolved = await db.scalar(
        select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.HUMAN_RESOLVED)
    )
    pending_approval = await db.scalar(
        select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.PENDING_APPROVAL)
    )
    
    # Tickets by priority
    priority_result = await db.execute(
        select(Ticket.priority, func.count(Ticket.id))
        .group_by(Ticket.priority)
    )
    tickets_by_priority = {str(priority): count for priority, count in priority_result}
    
    # Tickets by type
    type_result = await db.execute(
        select(Ticket.issue_type, func.count(Ticket.id))
        .group_by(Ticket.issue_type)
    )
    tickets_by_type = {str(issue_type): count for issue_type, count in type_result}
    
    # Tickets by status
    status_result = await db.execute(
        select(Ticket.status, func.count(Ticket.id))
        .group_by(Ticket.status)
    )
    tickets_by_status = {str(status): count for status, count in status_result}
    
    # Calculate average resolution time and AI success rate
    avg_resolution_time = None
    ai_success_rate = None
    
    if resolved_tickets > 0:
        # This is a simplified calculation - in production you'd want more sophisticated metrics
        ai_success_rate = (ai_resolved / total_tickets * 100) if total_tickets > 0 else 0
    
    return AnalyticsOverview(
        total_tickets=total_tickets or 0,
        open_tickets=open_tickets or 0,
        resolved_tickets=resolved_tickets or 0,
        ai_resolved_tickets=ai_resolved or 0,
        human_resolved_tickets=human_resolved or 0,
        pending_approval_tickets=pending_approval or 0,
        avg_resolution_time=avg_resolution_time,
        ai_success_rate=ai_success_rate,
        tickets_by_priority=tickets_by_priority,
        tickets_by_type=tickets_by_type,
        tickets_by_status=tickets_by_status
    )

# Comment routes
@router.post("/comments", response_model=CommentResponse)
async def create_comment(
    comment_data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Add a comment to a ticket"""
    # Verify ticket exists and user has access
    result = await db.execute(select(Ticket).where(Ticket.id == comment_data.ticket_id))
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Check permissions
    can_comment = (
        current_user.role in [UserRole.ADMIN, UserRole.AGENT] or
        ticket.created_by_id == current_user.id or
        ticket.assigned_to_id == current_user.id
    )
    
    if not can_comment:
        raise HTTPException(status_code=403, detail="Not authorized to comment on this ticket")
    
    comment = TicketComment(
        ticket_id=comment_data.ticket_id,
        user_id=current_user.id,
        content=comment_data.content,
        is_internal=comment_data.is_internal
    )
    
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    
    # Load user relationship
    result = await db.execute(
        select(TicketComment)
        .options(selectinload(TicketComment.user))
        .where(TicketComment.id == comment.id)
    )
    comment_with_user = result.scalar_one()
    
    return CommentResponse.model_validate(comment_with_user)

@router.get("/tickets/{ticket_id}/comments", response_model=List[CommentResponse])
async def get_ticket_comments(
    ticket_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all comments for a ticket"""
    # Verify ticket exists and user has access
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Check permissions
    can_view = (
        current_user.role in [UserRole.ADMIN, UserRole.AGENT] or
        ticket.created_by_id == current_user.id or
        ticket.assigned_to_id == current_user.id
    )
    
    if not can_view:
        raise HTTPException(status_code=403, detail="Not authorized to view comments")
    
    # Get comments
    query = select(TicketComment).options(selectinload(TicketComment.user)).where(
        TicketComment.ticket_id == ticket_id
    )
    
    # Non-admin/agent users can't see internal comments
    if current_user.role not in [UserRole.ADMIN, UserRole.AGENT]:
        query = query.where(TicketComment.is_internal == False)
    
    query = query.order_by(TicketComment.created_at.asc())
    
    result = await db.execute(query)
    comments = result.scalars().all()
    
    return [CommentResponse.model_validate(comment) for comment in comments]