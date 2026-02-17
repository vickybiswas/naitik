"""
Authentication routes.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session
from app.schemas.common import AuthToken, LoginRequest
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=AuthToken)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Login with email and password via Supabase Auth.
    Returns JWT access token.
    """
    result = await auth_service.login(request.email, request.password)
    return AuthToken(
        access_token=result["access_token"],
        token_type=result["token_type"],
        expires_in=result.get("expires_in"),
        user_id=result.get("user_id")
    )


@router.post("/signup")
async def signup(
    email: str,
    password: str,
    name: str = None
):
    """
    Sign up a new user via Supabase Auth.
    """
    return await auth_service.signup(email, password, name)


@router.post("/logout")
async def logout(access_token: str):
    """
    Logout user (invalidate token).
    """
    success = await auth_service.logout(access_token)
    return {"success": success}


@router.post("/refresh", response_model=AuthToken)
async def refresh_token(refresh_token: str):
    """
    Refresh access token using refresh token.
    """
    result = await auth_service.refresh_token(refresh_token)
    return AuthToken(
        access_token=result["access_token"],
        token_type=result["token_type"],
        expires_in=result.get("expires_in")
    )
