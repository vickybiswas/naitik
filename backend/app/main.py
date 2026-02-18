import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi

from app.core.config import get_settings
from app.routes import (
    users,
    roles,
    events,
    workflows,
    tasks,
    audit,
    notifications,
    auth,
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
        {"url": "https://api.naitik.local", "description": "Local mock server"},
        {"url": "/api", "description": "Relative path"}
    ]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    auth_header = request.headers.get("Authorization")
    logger.info(f"Incoming request: {request.method} {request.url.path} - Auth: {auth_header[:30] if auth_header else 'None'}")
    response = await call_next(request)
    return response

# Explicit handler for HTTPException to ensure internal errors are logged
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTPException {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all other unhandled exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    # Return 500 for unhandled errors with generic message
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Include API routers with /api prefix
app.include_router(auth.router, prefix="/api", tags=["Authentication"])
app.include_router(users.router, prefix="/api", tags=["Users"])
app.include_router(roles.router, prefix="/api", tags=["Roles"])
app.include_router(events.router, prefix="/api", tags=["Events"])
app.include_router(workflows.router, prefix="/api", tags=["Workflows"])
app.include_router(tasks.router, prefix="/api", tags=["Tasks"])
app.include_router(audit.router, prefix="/api", tags=["Audit"])
app.include_router(notifications.router, prefix="/api", tags=["Notifications"])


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
