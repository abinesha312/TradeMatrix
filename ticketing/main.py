"""
Main FastAPI application for the AI-Powered Ticketing System
"""
import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

# Add current directory to Python path
current_dir = Path(__file__).parent.absolute()
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from .database import create_tables, init_database
from .routes import router

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    print("Starting up ticketing system...")
    try:
        await create_tables()
        await init_database()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Error initializing database: {e}")
        # Don't fail startup if database init fails - might be temporary
    
    yield
    
    # Shutdown
    print("Shutting down ticketing system...")

# Create FastAPI app
app = FastAPI(
    title="AI-Powered Ticketing System",
    description="Centralized dashboard for ticket management with AI-driven resolution",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1", tags=["ticketing"])

# Health check endpoint
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI-Powered Ticketing System",
        "status": "online",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": "ticketing-system",
        "timestamp": "2024-01-01T00:00:00Z"
    }

# Serve static files for the frontend
frontend_path = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")
    
    @app.get("/dashboard/{path:path}")
    async def serve_frontend(path: str):
        """Serve frontend files"""
        file_path = frontend_path / path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        # Return index.html for SPA routing
        return FileResponse(frontend_path / "index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        reload_dirs=[str(current_dir)]
    )