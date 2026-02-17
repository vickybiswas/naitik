"""
FastAPI dependencies for authentication and database sessions.
"""
from typing import Optional
from uuid import UUID
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, AsyncSessionLocal
from app.core.security import verify_supabase_token, TokenPayload
from app.crud import user as user_crud


# HTTP Bearer security scheme
security = HTTPBearer(auto_error=False)


async def get_db_session() -> AsyncSession:
    """Get database session dependency."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def get_current_user_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> TokenPayload:
    """
    Get current user from JWT token.
    Validates Supabase JWT and returns TokenPayload.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return await verify_supabase_token(credentials.credentials)


async def get_current_user_id(
    token: TokenPayload = Depends(get_current_user_token)
) -> UUID:
    """Get current user ID from token."""
    try:
        return UUID(token.sub)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token"
        )


async def get_optional_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Optional[UUID]:
    """Get current user ID if authenticated, None otherwise."""
    if not credentials:
        return None
    
    try:
        token = await verify_supabase_token(credentials.credentials)
        return UUID(token.sub)
    except Exception:
        return None


class PermissionChecker:
    """Dependency for checking permissions."""
    
    def __init__(self, resource: str, action: str):
        self.resource = resource
        self.action = action
    
    async def __call__(
        self,
        user_id: UUID = Depends(get_current_user_id),
        db: AsyncSession = Depends(get_db_session)
    ) -> UUID:
        from app.services.rbac_service import rbac_service
        
        has_permission = await rbac_service.check_permission(
            db, user_id, self.resource, self.action
        )
        
        if not has_permission:
            # Check if global admin
            is_admin = await rbac_service.is_global_admin(db, user_id)
            if not is_admin:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission denied: {self.resource}:{self.action}"
                )
        
        return user_id


class AdminRequired:
    """Dependency for requiring admin access."""
    
    async def __call__(
        self,
        user_id: UUID = Depends(get_current_user_id),
        db: AsyncSession = Depends(get_db_session)
    ) -> UUID:
        from app.services.rbac_service import rbac_service
        
        is_admin = await rbac_service.is_global_admin(db, user_id)
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        return user_id


# Convenience instances
require_admin = AdminRequired()
