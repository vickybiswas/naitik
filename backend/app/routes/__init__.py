"""
Routes package - exports all routers.
"""
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.roles import router as roles_router
from app.routes.events import router as events_router
from app.routes.workflows import router as workflows_router
from app.routes.tasks import router as tasks_router
from app.routes.audit import router as audit_router
from app.routes.notifications import router as notifications_router

__all__ = [
    "auth_router",
    "users_router",
    "roles_router",
    "events_router",
    "workflows_router",
    "tasks_router",
    "audit_router",
    "notifications_router",
]
