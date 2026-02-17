"""
CRUD operations for User model.
"""
from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import User, UserRole, Role


async def get_user(db: AsyncSession, user_id: UUID) -> Optional[User]:
    """Get user by ID with roles eagerly loaded."""
    result = await db.execute(
        select(User)
        .options(selectinload(User.user_roles).selectinload(UserRole.role))
        .where(User.id == user_id, User.deleted == False)
    )
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """Get user by email."""
    result = await db.execute(
        select(User)
        .options(selectinload(User.user_roles).selectinload(UserRole.role))
        .where(User.email == email, User.deleted == False)
    )
    return result.scalar_one_or_none()


async def get_users(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[User]:
    """Get all users with pagination and eager loading."""
    result = await db.execute(
        select(User)
        .options(selectinload(User.user_roles).selectinload(UserRole.role))
        .where(User.deleted == False)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def create_user(db: AsyncSession, user_id: UUID, email: str, name: str) -> User:
    """Create a new user."""
    user = User(id=user_id, email=email, name=name)
    db.add(user)
    await db.flush()
    return user


async def get_user_primary_role_id(db: AsyncSession, user_id: UUID) -> Optional[str]:
    """Get user's primary role ID (first global role or first event role)."""
    result = await db.execute(
        select(UserRole)
        .options(selectinload(UserRole.role))
        .where(UserRole.user_id == user_id)
        .order_by(UserRole.created_at)
    )
    user_roles = list(result.scalars().all())
    
    if not user_roles:
        return None
    
    # Prefer global role
    for ur in user_roles:
        if ur.role and ur.role.access_level.value == "global":
            return str(ur.role_id)
    
    # Fall back to first role
    return str(user_roles[0].role_id) if user_roles else None
