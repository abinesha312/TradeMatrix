from fastapi import FastAPI
import asyncio

from .routers import tickets, analytics, approvals
from .services.db import engine
from .core.db_init import create_all


def create_app() -> FastAPI:
	app = FastAPI(title="AI Ticketing & Analytics API", version="0.1.0")
	app.include_router(tickets.router, prefix="/api/tickets", tags=["tickets"])
	app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
	app.include_router(approvals.router, prefix="/api/approvals", tags=["approvals"])

	@app.get("/health")
	async def health_check():
		return {"status": "ok"}

	return app


app = create_app()


@app.on_event("startup")
async def on_startup():
	try:
		await create_all(engine)
	except Exception:
		# Database may not be available; continue to allow app to start for health checks
		pass

