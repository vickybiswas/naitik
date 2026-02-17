"""
Security utilities for JWT validation and authentication.
"""
from datetime import datetime, timezone
from typing import Optional
from jose import jwt, JWTError
from fastapi import HTTPException, status
from app.core.config import get_settings
import httpx


settings = get_settings()


class TokenPayload:
    """Validated JWT payload."""
    def __init__(self, sub: str, email: Optional[str] = None, exp: Optional[int] = None):
        self.sub = sub  # User ID (UUID string)
        self.email = email
        self.exp = exp


async def verify_supabase_token(token: str) -> TokenPayload:
    """
    Verify Supabase JWT token.
    Returns TokenPayload with user_id (sub) on success.
    Raises HTTPException on failure.
    """
    try:
        # Decode JWT using Supabase JWT secret
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            audience="authenticated",
        )
        
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing subject"
            )
        
        # Check expiration
        exp = payload.get("exp")
        if exp and datetime.fromtimestamp(exp, tz=timezone.utc) < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        
        return TokenPayload(
            sub=user_id,
            email=payload.get("email"),
            exp=exp
        )
        
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )


async def get_supabase_user(token: str) -> dict:
    """
    Get user details from Supabase using token.
    Falls back to JWT payload if Supabase call fails.
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{settings.SUPABASE_URL}/auth/v1/user",
                headers={
                    "Authorization": f"Bearer {token}",
                    "apikey": settings.SUPABASE_ANON_KEY,
                }
            )
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
    
    # Fallback to JWT payload
    payload = await verify_supabase_token(token)
    return {"id": payload.sub, "email": payload.email}
