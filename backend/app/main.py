"""
Naitik Event Management API
Production-level FastAPI application with SQLAlchemy, Alembic, and Supabase Auth.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi

from app.core.config import get_settings
from app.routes import (
    auth_router,
    users_router,
    roles_router,
    events_router,
    workflows_router,
    tasks_router,
    audit_router,
    notifications_router,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("Starting Naitik Event Management API...")
    yield
    logger.info("Shutting down Naitik Event Management API...")


# Create FastAPI app
app = FastAPI(
    title="Naitik Event Management API",
    version="1.0.0",
    description="Complete event workflow management system with RBAC and DAG-based task dependencies",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom OpenAPI schema to match provided spec
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Naitik Event Management API",
        version="1.0.0",
        description="Complete event workflow management system with RBAC and DAG-based task dependencies",
        routes=app.routes,
    )
    
    # Add server URL
    openapi_schema["servers"] = [
        {"url": "https://api.naitik.local", "description": "Local mock server"}
    ]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )
    
    # Return 500 for unhandled errors with generic message
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Include API routers with /api prefix
app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(roles_router, prefix="/api")
app.include_router(events_router, prefix="/api")
app.include_router(workflows_router, prefix="/api")
app.include_router(tasks_router, prefix="/api")
app.include_router(audit_router, prefix="/api")
app.include_router(notifications_router, prefix="/api")


# Health check endpoint
@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.0.0"}


# Root endpoint
@app.get("/api/")
async def root():
    """Root API endpoint."""
    return {
        "message": "Naitik Event Management API",
        "version": "1.0.0",
        "docs": "/docs"
    }
