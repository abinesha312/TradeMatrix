from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import uvicorn

from database import engine, SessionLocal, Base
from models import Ticket, User, Analytics
from schemas import (
    TicketCreate, TicketUpdate, TicketResponse,
    UserCreate, UserLogin, Token,
    AnalyticsSummary, TrendData
)
from auth import get_current_user, create_access_token, verify_password, get_password_hash
from ai_resolver import AIResolver
import crud

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Ticketing System", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI Resolver
ai_resolver = AIResolver()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "AI Ticketing System API", "version": "1.0.0"}

# Authentication endpoints
@app.post("/api/auth/register", response_model=Token)
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user.password)
    db_user = crud.create_user(db, user, hashed_password)
    access_token = create_access_token(data={"sub": db_user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/auth/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": db_user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# Ticket endpoints
@app.get("/api/tickets", response_model=List[TicketResponse])
def get_tickets(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    resolution_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tickets = crud.get_tickets(
        db, skip=skip, limit=limit,
        status=status, priority=priority,
        resolution_type=resolution_type
    )
    return tickets

@app.post("/api/tickets", response_model=TicketResponse)
async def create_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_ticket = crud.create_ticket(db, ticket, current_user.id)
    
    # Attempt AI resolution
    if ticket.auto_resolve:
        try:
            resolution = await ai_resolver.resolve_ticket(
                ticket.title,
                ticket.description,
                ticket.issue_type
            )
            
            if resolution["success"]:
                db_ticket = crud.update_ticket_resolution(
                    db, db_ticket.id,
                    resolution_type="AI",
                    resolution_details=resolution["solution"],
                    status="resolved"
                )
            else:
                db_ticket = crud.update_ticket_resolution(
                    db, db_ticket.id,
                    resolution_type="pending_human",
                    resolution_details=resolution.get("reason", "AI unable to resolve"),
                    status="escalated"
                )
        except Exception as e:
            print(f"AI resolution error: {e}")
            db_ticket.status = "escalated"
            db_ticket.resolution_type = "pending_human"
            db.commit()
    
    return db_ticket

@app.get("/api/tickets/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = crud.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@app.put("/api/tickets/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    ticket_update: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = crud.update_ticket(db, ticket_id, ticket_update)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@app.post("/api/tickets/{ticket_id}/resolve")
async def resolve_ticket(
    ticket_id: int,
    resolution_details: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = crud.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if resolution_details.get("use_ai", False):
        # Attempt AI resolution
        resolution = await ai_resolver.resolve_ticket(
            ticket.title,
            ticket.description,
            ticket.issue_type
        )
        
        if resolution["success"]:
            ticket = crud.update_ticket_resolution(
                db, ticket_id,
                resolution_type="AI",
                resolution_details=resolution["solution"],
                status="resolved"
            )
        else:
            raise HTTPException(status_code=400, detail="AI unable to resolve ticket")
    else:
        # Human resolution
        ticket = crud.update_ticket_resolution(
            db, ticket_id,
            resolution_type="human",
            resolution_details=resolution_details.get("solution", ""),
            status="pending_approval",
            resolved_by_id=current_user.id
        )
    
    return ticket

@app.post("/api/tickets/{ticket_id}/approve")
def approve_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = crud.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if ticket.status != "pending_approval":
        raise HTTPException(status_code=400, detail="Ticket not pending approval")
    
    ticket = crud.approve_ticket(db, ticket_id, current_user.id)
    return ticket

# Analytics endpoints
@app.get("/api/analytics/summary", response_model=AnalyticsSummary)
def get_analytics_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return crud.get_analytics_summary(db)

@app.get("/api/analytics/trends", response_model=List[TrendData])
def get_ticket_trends(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return crud.get_ticket_trends(db, days)

@app.get("/api/analytics/ai-effectiveness")
def get_ai_effectiveness(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return crud.get_ai_effectiveness_metrics(db)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)