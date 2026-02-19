"""
Authentication service using Supabase Auth.
"""
from typing import Optional
import httpx
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import get_settings


settings = get_settings()


class AuthService:
    """Service for Supabase authentication."""
    
    @staticmethod
    async def login(email: str, password: str, db: Optional[AsyncSession] = None) -> dict:
        """
        Login user via Supabase Auth.
        Returns access token and user info on success.
        """
        # DEV BYPASS for local admin
        if email == "user@example.com" and password == "admin" and db:
             from sqlalchemy import select
             from app.models.user import User
             from jose import jwt
             from datetime import datetime, timedelta, timezone

             result = await db.execute(select(User).where(User.email == email))
             user = result.scalars().first()
             if user:
                 now = datetime.now(timezone.utc)
                 # Generate Supabase-compatible JWT
                 payload = {
                     "sub": str(user.id),
                     "email": user.email,
                     "exp": now + timedelta(hours=24),
                     "iat": now,
                     "aud": "authenticated", 
                     "role": "authenticated"
                 }
                 
                 token = jwt.encode(payload, settings.SUPABASE_JWT_SECRET, algorithm="HS256")
                 
                 return {
                     "access_token": token,
                     "token_type": "bearer",
                     "expires_in": 86400,
                     "user_id": str(user.id),
                     "user": {
                         "id": str(user.id),
                         "email": user.email,
                         "role": "authenticated"
                     }
                 }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.SUPABASE_URL}/auth/v1/token?grant_type=password",
                headers={
                    "apikey": settings.SUPABASE_ANON_KEY,
                    "Content-Type": "application/json",
                },
                json={
                    "email": email,
                    "password": password,
                }
            )
            
            if response.status_code != 200:
                error_detail = "Invalid credentials"
                try:
                    error_data = response.json()
                    error_detail = error_data.get("error_description", error_data.get("msg", error_detail))
                except Exception:
                    pass
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=error_detail
                )
            
            data = response.json()
            return {
                "access_token": data.get("access_token"),
                "token_type": "bearer",
                "expires_in": data.get("expires_in"),
                "user_id": data.get("user", {}).get("id"),
                "user": data.get("user"),
            }
    
    @staticmethod
    async def signup(email: str, password: str, name: str = None) -> dict:
        """
        Sign up a new user via Supabase Auth.
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.SUPABASE_URL}/auth/v1/signup",
                headers={
                    "apikey": settings.SUPABASE_ANON_KEY,
                    "Content-Type": "application/json",
                },
                json={
                    "email": email,
                    "password": password,
                    "data": {"name": name} if name else {},
                }
            )
            
            if response.status_code not in (200, 201):
                error_detail = "Signup failed"
                try:
                    error_data = response.json()
                    error_detail = error_data.get("error_description", error_data.get("msg", error_detail))
                except Exception:
                    pass
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=error_detail
                )
            
            data = response.json()
            return {
                "user_id": data.get("user", {}).get("id"),
                "email": data.get("user", {}).get("email"),
                "message": "User created successfully. Please check email for verification.",
            }
    
    @staticmethod
    async def get_user(access_token: str) -> Optional[dict]:
        """
        Get current user info from Supabase.
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.SUPABASE_URL}/auth/v1/user",
                headers={
                    "apikey": settings.SUPABASE_ANON_KEY,
                    "Authorization": f"Bearer {access_token}",
                }
            )
            
            if response.status_code != 200:
                return None
            
            return response.json()
    
    @staticmethod
    async def logout(access_token: str) -> bool:
        """
        Logout user (invalidate token) via Supabase.
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.SUPABASE_URL}/auth/v1/logout",
                headers={
                    "apikey": settings.SUPABASE_ANON_KEY,
                    "Authorization": f"Bearer {access_token}",
                }
            )
            return response.status_code == 204
    
    @staticmethod
    async def refresh_token(refresh_token: str) -> dict:
        """
        Refresh access token using refresh token.
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.SUPABASE_URL}/auth/v1/token?grant_type=refresh_token",
                headers={
                    "apikey": settings.SUPABASE_ANON_KEY,
                    "Content-Type": "application/json",
                },
                json={"refresh_token": refresh_token}
            )
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token"
                )
            
            data = response.json()
            return {
                "access_token": data.get("access_token"),
                "token_type": "bearer",
                "expires_in": data.get("expires_in"),
            }


auth_service = AuthService()
