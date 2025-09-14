"""
Database initialization script with sample data
"""
import asyncio
from datetime import datetime, timedelta
import random
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
from models import User, Ticket, Analytics
from auth import get_password_hash

def init_database():
    """Initialize database with tables and sample data"""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created")
    
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_users = db.query(User).count()
        if existing_users > 0:
            print("ℹ️  Database already contains data, skipping initialization")
            return
        
        # Create sample users
        users = [
            User(
                email="admin@example.com",
                username="admin",
                full_name="System Administrator",
                hashed_password=get_password_hash("admin123"),
                is_admin=True,
                is_active=True
            ),
            User(
                email="john.doe@example.com",
                username="johndoe",
                full_name="John Doe",
                hashed_password=get_password_hash("password123"),
                is_active=True
            ),
            User(
                email="jane.smith@example.com",
                username="janesmith",
                full_name="Jane Smith",
                hashed_password=get_password_hash("password123"),
                is_active=True
            ),
        ]
        
        for user in users:
            db.add(user)
        db.commit()
        print(f"✅ Created {len(users)} sample users")
        
        # Create sample tickets
        issue_types = ["bug", "feature", "support", "maintenance"]
        priorities = ["low", "medium", "high", "critical"]
        statuses = ["open", "in_progress", "escalated", "pending_approval", "resolved", "closed"]
        
        sample_tickets = [
            {
                "title": "Login page not loading",
                "description": "Users are reporting that the login page shows a blank screen after the latest update.",
                "issue_type": "bug",
                "priority": "critical",
            },
            {
                "title": "Add dark mode support",
                "description": "Many users have requested a dark mode option for better visibility in low-light conditions.",
                "issue_type": "feature",
                "priority": "medium",
            },
            {
                "title": "Password reset not working",
                "description": "The password reset email is not being sent to users when they request it.",
                "issue_type": "bug",
                "priority": "high",
            },
            {
                "title": "Database backup automation",
                "description": "Set up automated daily backups for the production database.",
                "issue_type": "maintenance",
                "priority": "high",
            },
            {
                "title": "How to export data to CSV?",
                "description": "I need help exporting my ticket data to a CSV file for reporting purposes.",
                "issue_type": "support",
                "priority": "low",
            },
            {
                "title": "Performance issues with large datasets",
                "description": "The application becomes very slow when loading more than 1000 tickets at once.",
                "issue_type": "bug",
                "priority": "high",
            },
            {
                "title": "Add email notifications",
                "description": "Send email notifications when tickets are assigned or status changes.",
                "issue_type": "feature",
                "priority": "medium",
            },
            {
                "title": "SSL certificate renewal",
                "description": "The SSL certificate expires next month and needs to be renewed.",
                "issue_type": "maintenance",
                "priority": "critical",
            },
            {
                "title": "Mobile app crashes on startup",
                "description": "The mobile application crashes immediately after opening on iOS devices.",
                "issue_type": "bug",
                "priority": "critical",
            },
            {
                "title": "Integration with Slack",
                "description": "Request to integrate the ticketing system with Slack for real-time notifications.",
                "issue_type": "feature",
                "priority": "low",
            },
        ]
        
        tickets = []
        for i, ticket_data in enumerate(sample_tickets):
            # Randomly assign creation time within last 30 days
            created_at = datetime.utcnow() - timedelta(days=random.randint(0, 30))
            
            # Randomly determine status and resolution
            status = random.choice(statuses)
            resolution_type = None
            resolution_details = None
            resolution_time = None
            resolved_by_id = None
            approved_by_id = None
            ai_confidence_score = None
            ai_attempts = 0
            
            if status in ["resolved", "closed"]:
                resolution_type = random.choice(["AI", "human"])
                resolution_time = created_at + timedelta(hours=random.randint(1, 48))
                
                if resolution_type == "AI":
                    resolution_details = f"AI successfully resolved the issue: {ticket_data['title']}"
                    ai_confidence_score = random.uniform(0.7, 0.95)
                    ai_attempts = random.randint(1, 3)
                else:
                    resolution_details = f"Manual resolution provided by support team for: {ticket_data['title']}"
                    resolved_by_id = random.choice([2, 3])  # John or Jane
                    if status == "closed":
                        approved_by_id = 1  # Admin approved
            elif status == "escalated":
                resolution_type = "pending_human"
                ai_attempts = random.randint(1, 3)
                ai_confidence_score = random.uniform(0.3, 0.6)
            
            ticket = Ticket(
                title=ticket_data["title"],
                description=ticket_data["description"],
                issue_type=ticket_data["issue_type"],
                priority=ticket_data["priority"],
                status=status,
                resolution_type=resolution_type,
                resolution_details=resolution_details,
                resolution_time=resolution_time,
                created_at=created_at,
                created_by_id=random.choice([1, 2, 3]),
                resolved_by_id=resolved_by_id,
                approved_by_id=approved_by_id,
                ai_confidence_score=ai_confidence_score,
                ai_attempts=ai_attempts,
                closed_at=resolution_time if status == "closed" else None
            )
            tickets.append(ticket)
            db.add(ticket)
        
        db.commit()
        print(f"✅ Created {len(tickets)} sample tickets")
        
        # Create initial analytics entry
        total_tickets = len(tickets)
        open_tickets = sum(1 for t in tickets if t.status == "open")
        resolved_tickets = sum(1 for t in tickets if t.status == "resolved")
        escalated_tickets = sum(1 for t in tickets if t.status == "escalated")
        ai_resolved = sum(1 for t in tickets if t.resolution_type == "AI")
        human_resolved = sum(1 for t in tickets if t.resolution_type == "human")
        pending_approval = sum(1 for t in tickets if t.status == "pending_approval")
        
        analytics = Analytics(
            total_tickets=total_tickets,
            open_tickets=open_tickets,
            resolved_tickets=resolved_tickets,
            escalated_tickets=escalated_tickets,
            ai_resolved=ai_resolved,
            human_resolved=human_resolved,
            pending_approval=pending_approval,
            avg_resolution_time_hours=24.5,
            ai_success_rate=(ai_resolved / total_tickets * 100) if total_tickets > 0 else 0,
            escalation_rate=(escalated_tickets / total_tickets * 100) if total_tickets > 0 else 0,
            tickets_created_today=random.randint(2, 8),
            tickets_resolved_today=random.randint(1, 6)
        )
        db.add(analytics)
        db.commit()
        print("✅ Created initial analytics data")
        
        print("\n🎉 Database initialization complete!")
        print("\n📧 Sample user credentials:")
        print("  Admin: admin@example.com / admin123")
        print("  User 1: john.doe@example.com / password123")
        print("  User 2: jane.smith@example.com / password123")
        
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_database()