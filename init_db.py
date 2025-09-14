#!/usr/bin/env python3
"""
Database initialization script for the ticketing system
"""
import asyncio
import sys
from pathlib import Path

# Add ticketing directory to path
ticketing_dir = Path(__file__).parent / "ticketing"
sys.path.insert(0, str(ticketing_dir))

from ticketing.database import create_tables, init_database

async def main():
    """Initialize the database"""
    print("Initializing ticketing system database...")
    
    try:
        # Create tables
        print("Creating database tables...")
        await create_tables()
        print("✓ Tables created successfully")
        
        # Initialize with default data
        print("Initializing default data...")
        await init_database()
        print("✓ Default data initialized successfully")
        
        print("\nDatabase initialization completed!")
        print("\nDefault users created:")
        print("- Admin: username='admin', password='admin123'")
        print("- Agent: username='agent1', password='agent123'")
        print("- User: username='user1', password='user123'")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())