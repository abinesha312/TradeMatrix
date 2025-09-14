"""
Database configuration and connection setup
"""
import os
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import sessionmaker
from .models import Base
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql+asyncpg://postgres:password@localhost:5432/ticketing_system"
)

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=True,  # Set to False in production
    future=True,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def create_tables():
    """Create all database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    """Dependency to get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def init_database():
    """Initialize database with default data"""
    from .models import User, UserRole
    from .auth import get_password_hash
    
    async with AsyncSessionLocal() as session:
        try:
            # Check if admin user exists
            from sqlalchemy import select
            result = await session.execute(
                select(User).where(User.username == "admin")
            )
            admin_user = result.scalar_one_or_none()
            
            if not admin_user:
                # Create default admin user
                admin_user = User(
                    username="admin",
                    email="admin@company.com",
                    full_name="System Administrator",
                    hashed_password=get_password_hash("admin123"),
                    role=UserRole.ADMIN,
                    is_active=True
                )
                session.add(admin_user)
                
                # Create a sample agent user
                agent_user = User(
                    username="agent1",
                    email="agent1@company.com",
                    full_name="Support Agent",
                    hashed_password=get_password_hash("agent123"),
                    role=UserRole.AGENT,
                    is_active=True
                )
                session.add(agent_user)
                
                # Create a sample regular user
                regular_user = User(
                    username="user1",
                    email="user1@company.com",
                    full_name="Regular User",
                    hashed_password=get_password_hash("user123"),
                    role=UserRole.USER,
                    is_active=True
                )
                session.add(regular_user)
                
                await session.commit()
                print("Default users created successfully")
            else:
                print("Admin user already exists")
                
        except Exception as e:
            await session.rollback()
            print(f"Error initializing database: {e}")
            raise