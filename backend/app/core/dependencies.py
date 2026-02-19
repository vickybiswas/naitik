from typing import Annotated, Generator, Optional

from app.schemas.enums import AccessLevel, ResourceType, ActionType

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from supabase import create_client, Client
from jose import jwt

from app.core.config import get_settings
from app.core.database import get_db
from app.models.user import User
from app.crud.crud_user import user as user_crud

settings = get_settings()
security = HTTPBearer(auto_error=False)

import logging
logger = logging.getLogger(__name__)

async def get_current_user(
    db: Annotated[AsyncSession, Depends(get_db)],
    token: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)] = None,
    # request is still useful for manual logs if needed
    request: Request = None
) -> User:
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No credentials provided or invalid Authorization header format"
        )
        
    logger.info(f"AUTHENTICATION ATTEMPT START: Token prefix {token.credentials[:20]}...")
    
    # Use security utility to verify token
    from app.core.security import verify_supabase_token, get_supabase_user
    from uuid import UUID
    
    try:
        # Basic decode to check issuer mismatch first for debugging
        unverified = jwt.get_unverified_claims(token.credentials)
        token_iss = unverified.get("iss", "")
        expected_iss = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1"
        
        logger.info(f"Auth check - Token iss: {token_iss}, Expected: {expected_iss}")
        
        if token_iss != expected_iss:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Issuer mismatch. Token iss: {token_iss}, Expected: {expected_iss}. Check your .env SUPABASE_URL."
            )

        token_data = await verify_supabase_token(token.credentials)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token verification failed: {str(e)}"
        )

    user_id = token_data.sub
    
    # Check if user exists in our DB
    user = await user_crud.get_with_roles(db, user_id)
    
    if not user:
        # Sync user from Supabase if missing locally
        try:
            supabase_user = await get_supabase_user(token.credentials)
            
            # Create user in public.users
            from app.schemas.user import UserCreate
            user_in = UserCreate(
                email=supabase_user.get("email", ""),
                name=supabase_user.get("user_metadata", {}).get("name") or supabase_user.get("email", "User"),
            )
            
            # Manual insert to ensure ID matches Supabase auth.users.id
            from app.models.user import User as UserModel
            from app.models.role import Role
            from app.models.user import UserRole
            from sqlalchemy import select
            
            user = UserModel(
                id=UUID(user_id),
                email=user_in.email,
                name=user_in.name
            )
            db.add(user)
            await db.flush() # Get user into session to use ID for role assignment
            
            # Fetch default Viewer role or fallback to any role
            result = await db.execute(select(Role).where(Role.name == "Viewer"))
            default_role = result.scalar_one_or_none()
            
            if not default_role:
                # If no Viewer role, try any role (e.g. Admin if it's the only one)
                result = await db.execute(select(Role).limit(1))
                default_role = result.scalar_one_or_none()
            
            if default_role:
                 ur = UserRole(user_id=user.id, role_id=default_role.id)
                 db.add(ur)

            await db.commit()
            await db.refresh(user)
            
            # Re-fetch with roles
            user = await user_crud.get_with_roles(db, user_id)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"User sync failed: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"User sync failed: {str(e)}"
            )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found even after sync attempt"
        )

    return user

async def get_current_user_token(
    token: Annotated[HTTPAuthorizationCredentials, Depends(security)]
) -> str:
    """
    Return the raw JWT token.
    """
    return token.credentials

async def get_current_user_id(
    user: Annotated[User, Depends(get_current_user)]
) -> str:
    """
    Return the current user's ID.
    """
    return str(user.id)

async def get_optional_user_id(
    token: Annotated[HTTPAuthorizationCredentials | None, Depends(security)] = None
) -> str | None:
    """
    Return user ID if authenticated, else None.
    """
    if not token:
        return None
    try:
        unverified = jwt.get_unverified_claims(token.credentials)
        sub = unverified.get("sub")
        return sub
    except:
        return None

class PermissionChecker:
    def __init__(self, resource: ResourceType, action: ActionType):
        self.resource = resource
        self.action = action

    async def __call__(self, user: Annotated[User, Depends(get_current_user)], db: Annotated[AsyncSession, Depends(get_db)]):
        # 1. Check global admin/superadmin
        for user_role in user.roles:
            if user_role.role and user_role.role.access_level == AccessLevel.GLOBAL:
                return True
                
        # 2. Check specific permission across all user's roles
        # Collect all permission pairs (resource, action) for the user
        for user_role in user.roles:
            if not user_role.role:
                continue
            for perm in user_role.role.permissions:
                if perm.resource == self.resource and perm.action == self.action:
                    return True
        
        # 3. Fail if no matching permission found
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Not enough permissions for {self.resource}:{self.action}"
        )

async def require_admin(
    user: Annotated[User, Depends(get_current_user)]
) -> User:
    """
    Require the user to have global admin access.
    """
    is_admin = False
    for user_role in user.roles:
        if user_role.role and user_role.role.access_level == AccessLevel.GLOBAL:
            is_admin = True
            break
    
    if not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return user

AdminRequired = Annotated[User, Depends(require_admin)]
