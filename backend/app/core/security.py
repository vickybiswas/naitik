"""
Security utilities for JWT validation and authentication using Supabase.
"""
from datetime import datetime, timezone
from typing import Optional
from jose import jwt, JWTError, jwk
from fastapi import HTTPException, status
from app.core.config import get_settings
import httpx
import json

settings = get_settings()

# Cache for JWKS
_jwks_cache = None
_jwks_cache_time = None
JWKS_CACHE_TTL = 3600  # 1 hour


import logging
logger = logging.getLogger(__name__)

class TokenPayload:
    """Validated JWT payload."""
    def __init__(self, sub: str, email: Optional[str] = None, exp: Optional[int] = None):
        self.sub = sub  # User ID (UUID string)
        self.email = email
        self.exp = exp


async def get_jwks():
    """Fetch JWKS from Supabase with caching."""
    global _jwks_cache, _jwks_cache_time
    
    now = datetime.now(timezone.utc).timestamp()
    
    if _jwks_cache and _jwks_cache_time and (now - _jwks_cache_time) < JWKS_CACHE_TTL:
        return _jwks_cache
    
    async with httpx.AsyncClient() as client:
        try:
            url = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/.well-known/jwks.json"
            response = await client.get(url)
            if response.status_code == 200:
                _jwks_cache = response.json()
                _jwks_cache_time = now
                return _jwks_cache
            return {"error": f"JWKS fetch failed with status {response.status_code}"}
        except Exception as e:
            return {"error": f"JWKS fetch exception: {str(e)}"}
    
    return {"error": "JWKS fetch returned None"}


async def verify_supabase_token(token: str) -> TokenPayload:
    """
    Verify Supabase JWT token.
    Uses JWKS for asymmetric verification, falls back to symmetric if JWKS unavailable.
    Returns TokenPayload with user_id (sub) on success.
    Raises HTTPException on failure.
    """
    try:
        # First, try to decode header to get key ID
        unverified_header = jwt.get_unverified_header(token)
        unverified_claims = jwt.get_unverified_claims(token)
        
        # Try JWKS verification first (asymmetric)
        jwks = await get_jwks()
        
        if isinstance(jwks, dict) and jwks.get("keys"):
            kid = unverified_header.get("kid")
            logger.info(f"Looking for kid {kid} in JWKS...")
            
            # Find matching key
            key_data = None
            for key in jwks["keys"]:
                if key.get("kid") == kid:
                    key_data = key
                    break
            
            if key_data:
                logger.info(f"JWKS match found for kid: {kid}. Alg: {key_data.get('alg')}")
                # Verify with public key
                try:
                    public_key = jwk.construct(key_data)
                    logger.info("Public key constructed from JWK. Decoding...")
                    payload = jwt.decode(
                        token,
                        public_key,
                        algorithms=[key_data.get("alg", "RS256")],
                        audience="authenticated",
                        options={"verify_aud": False}
                    )
                    logger.info("JWT decode successful.")
                    
                    user_id = payload.get("sub")
                    if not user_id:
                        raise HTTPException(
                            status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid token: missing subject"
                        )
                    
                    return TokenPayload(
                        sub=user_id,
                        email=payload.get("email"),
                        exp=payload.get("exp")
                    )
                except JWTError as e:
                    logger.warning(f"Asymmetric verification failed: {str(e)}")
                    # Don't just pass, log the error if kid matched but decode failed
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=f"Asymmetric verification failed for kid {kid}: {str(e)}"
                    )
            else:
                logger.info(f"No matching key found in JWKS for kid: {kid}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=f"No matching key found in JWKS for kid: {kid}"
                )
        elif isinstance(jwks, dict) and "error" in jwks:
             logger.error(f"JWKS fetch error: {jwks['error']}")
             raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"JWKS fetch failed: {jwks['error']}"
            )
        else:
             logger.error(f"Unexpected JWKS result: {jwks}")
             raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid JWKS response structure"
            )
        
        # Fall back to symmetric verification using JWT secret
        if settings.SUPABASE_JWT_SECRET and not settings.SUPABASE_JWT_SECRET.startswith("your-"):
            try:
                payload = jwt.decode(
                    token,
                    settings.SUPABASE_JWT_SECRET,
                    algorithms=["HS256"],
                    audience="authenticated",
                    options={"verify_aud": False}
                )
                
                user_id = payload.get("sub")
                if not user_id:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Symmetric decode failed: missing subject"
                    )
                
                return TokenPayload(
                    sub=user_id,
                    email=payload.get("email"),
                    exp=payload.get("exp")
                )
            except JWTError as e:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=f"Symmetric verification failed: {str(e)}"
                )
        
        # If we got here, we have no verified payload
        jwks_error = jwks.get("error") if isinstance(jwks, dict) else None
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Verification failed. JWKS error: {jwks_error}, Secret present: {not settings.SUPABASE_JWT_SECRET.startswith('your-')}. Header alg: {unverified_header.get('alg')}"
        )
        
    except HTTPException:
        raise
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token verification failed: {str(e)}"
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
