"""
Pydantic schemas for API requests and responses
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, UUID4
from .models import TicketStatus, TicketPriority, IssueType, ResolutionMethod, UserRole

# User Schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=100)
    role: UserRole = UserRole.USER
    is_active: bool = True

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100)

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None

class UserResponse(UserBase):
    id: UUID4
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Authentication Schemas
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse

# Ticket Schemas
class TicketBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    issue_type: IssueType
    priority: TicketPriority = TicketPriority.MEDIUM

class TicketCreate(TicketBase):
    pass

class TicketUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=5, max_length=200)
    description: Optional[str] = Field(None, min_length=10)
    issue_type: Optional[IssueType] = None
    priority: Optional[TicketPriority] = None
    status: Optional[TicketStatus] = None
    assigned_to_id: Optional[UUID4] = None
    resolution_details: Optional[str] = None

class TicketResponse(TicketBase):
    id: UUID4
    ticket_number: str
    status: TicketStatus
    resolution_method: Optional[ResolutionMethod] = None
    resolution_details: Optional[str] = None
    ai_confidence_score: Optional[float] = None
    ai_processing_time: Optional[float] = None
    human_processing_time: Optional[float] = None
    created_by_id: UUID4
    assigned_to_id: Optional[UUID4] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    created_by: Optional[UserResponse] = None
    assigned_to: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

# Comment Schemas
class CommentBase(BaseModel):
    content: str = Field(..., min_length=1)
    is_internal: bool = False

class CommentCreate(CommentBase):
    ticket_id: UUID4

class CommentResponse(CommentBase):
    id: UUID4
    ticket_id: UUID4
    user_id: UUID4
    created_at: datetime
    updated_at: Optional[datetime] = None
    user: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

# AI Resolution Schemas
class AIResolutionAttemptResponse(BaseModel):
    id: UUID4
    ticket_id: UUID4
    ai_model: str
    prompt_used: str
    ai_response: str
    confidence_score: float
    processing_time: float
    was_successful: bool
    failure_reason: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Approval Schemas
class TicketApprovalCreate(BaseModel):
    ticket_id: UUID4
    is_approved: bool
    approval_notes: Optional[str] = None

class TicketApprovalResponse(BaseModel):
    id: UUID4
    ticket_id: UUID4
    approver_id: UUID4
    is_approved: bool
    approval_notes: Optional[str] = None
    created_at: datetime
    approver: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

# Analytics Schemas
class AnalyticsOverview(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    ai_resolved_tickets: int
    human_resolved_tickets: int
    pending_approval_tickets: int
    avg_resolution_time: Optional[float] = None
    ai_success_rate: Optional[float] = None
    tickets_by_priority: dict
    tickets_by_type: dict
    tickets_by_status: dict

class ResolutionTimeMetrics(BaseModel):
    avg_ai_resolution_time: Optional[float] = None
    avg_human_resolution_time: Optional[float] = None
    fastest_resolution_time: Optional[float] = None
    slowest_resolution_time: Optional[float] = None

class TicketTrendData(BaseModel):
    date: datetime
    total_tickets: int
    ai_resolved: int
    human_resolved: int
    pending: int

class TicketListResponse(BaseModel):
    tickets: List[TicketResponse]
    total_count: int
    page: int
    page_size: int
    total_pages: int

# Search and Filter Schemas
class TicketFilters(BaseModel):
    status: Optional[List[TicketStatus]] = None
    priority: Optional[List[TicketPriority]] = None
    issue_type: Optional[List[IssueType]] = None
    assigned_to_id: Optional[UUID4] = None
    created_by_id: Optional[UUID4] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    search: Optional[str] = None

class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)

# AI Request Schema
class AIResolutionRequest(BaseModel):
    ticket_id: UUID4
    force_retry: bool = False