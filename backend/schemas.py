from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Ticket schemas
class TicketBase(BaseModel):
    title: str
    description: str
    issue_type: str  # bug, feature, support, maintenance
    priority: str  # low, medium, high, critical

class TicketCreate(TicketBase):
    auto_resolve: bool = True

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    issue_type: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    resolution_details: Optional[str] = None

class TicketResponse(TicketBase):
    id: int
    status: str
    resolution_type: Optional[str]
    resolution_details: Optional[str]
    resolution_time: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    closed_at: Optional[datetime]
    ai_confidence_score: Optional[float]
    ai_attempts: int
    escalation_reason: Optional[str]
    created_by_id: int
    resolved_by_id: Optional[int]
    approved_by_id: Optional[int]
    
    class Config:
        from_attributes = True

# Comment schemas
class CommentCreate(BaseModel):
    content: str

class CommentResponse(BaseModel):
    id: int
    ticket_id: int
    user_id: int
    content: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Analytics schemas
class AnalyticsSummary(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    escalated_tickets: int
    ai_resolved: int
    human_resolved: int
    pending_approval: int
    avg_resolution_time_hours: float
    ai_success_rate: float
    escalation_rate: float

class TrendData(BaseModel):
    date: datetime
    tickets_created: int
    tickets_resolved: int
    ai_resolutions: int
    human_resolutions: int

class AIEffectiveness(BaseModel):
    total_ai_attempts: int
    successful_resolutions: int
    failed_resolutions: int
    success_rate: float
    avg_confidence_score: float
    common_failure_reasons: List[dict]