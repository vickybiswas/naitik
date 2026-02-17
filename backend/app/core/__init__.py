"""
Core package exports.
"""
from app.core.config import Settings, get_settings
from app.core.database import Base, engine, AsyncSessionLocal, get_db
from app.core.security import verify_supabase_token, TokenPayload
from app.core.dependencies import (
    get_db_session,
    get_current_user_id,
    get_current_user_token,
    get_optional_user_id,
    PermissionChecker,
    AdminRequired,
    require_admin,
)

__all__ = [
    "Settings",
    "get_settings",
    "Base",
    "engine",
    "AsyncSessionLocal",
    "get_db",
    "verify_supabase_token",
    "TokenPayload",
    "get_db_session",
    "get_current_user_id",
    "get_current_user_token",
    "get_optional_user_id",
    "PermissionChecker",
    "AdminRequired",
    "require_admin",
]
