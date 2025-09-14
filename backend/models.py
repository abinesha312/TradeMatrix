from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    created_tickets = relationship("Ticket", back_populates="creator", foreign_keys="Ticket.created_by_id")
    resolved_tickets = relationship("Ticket", back_populates="resolver", foreign_keys="Ticket.resolved_by_id")
    approved_tickets = relationship("Ticket", back_populates="approver", foreign_keys="Ticket.approved_by_id")

class Ticket(Base):
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    issue_type = Column(String, nullable=False)  # bug, feature, support, maintenance
    priority = Column(String, nullable=False)  # low, medium, high, critical
    status = Column(String, nullable=False, default="open")  # open, in_progress, escalated, pending_approval, resolved, closed
    
    # Resolution fields
    resolution_type = Column(String)  # AI, human, pending_human
    resolution_details = Column(Text)
    resolution_time = Column(DateTime(timezone=True))
    
    # User relationships
    created_by_id = Column(Integer, ForeignKey("users.id"))
    resolved_by_id = Column(Integer, ForeignKey("users.id"))
    approved_by_id = Column(Integer, ForeignKey("users.id"))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    closed_at = Column(DateTime(timezone=True))
    
    # AI fields
    ai_confidence_score = Column(Float)
    ai_attempts = Column(Integer, default=0)
    escalation_reason = Column(Text)
    
    # Relationships
    creator = relationship("User", back_populates="created_tickets", foreign_keys=[created_by_id])
    resolver = relationship("User", back_populates="resolved_tickets", foreign_keys=[resolved_by_id])
    approver = relationship("User", back_populates="approved_tickets", foreign_keys=[approved_by_id])
    comments = relationship("Comment", back_populates="ticket")

class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    ticket = relationship("Ticket", back_populates="comments")
    user = relationship("User")

class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Ticket counts
    total_tickets = Column(Integer, default=0)
    open_tickets = Column(Integer, default=0)
    resolved_tickets = Column(Integer, default=0)
    escalated_tickets = Column(Integer, default=0)
    
    # Resolution metrics
    ai_resolved = Column(Integer, default=0)
    human_resolved = Column(Integer, default=0)
    pending_approval = Column(Integer, default=0)
    
    # Performance metrics
    avg_resolution_time_hours = Column(Float)
    ai_success_rate = Column(Float)
    escalation_rate = Column(Float)
    
    # Volume metrics
    tickets_created_today = Column(Integer, default=0)
    tickets_resolved_today = Column(Integer, default=0)