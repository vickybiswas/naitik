from typing import Any, Dict, List, Optional, Union
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.user import User, UserRole
from app.models.role import Role
from app.schemas.user import UserCreate, UserUpdate # Assuming UserUpdate exists or reusing Create

class CRUDUser(CRUDBase[User, UserCreate, UserCreate]):
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        result = await db.execute(select(User).where(User.email == email))
        return result.scalars().first()
    
    async def get_with_roles(self, db: AsyncSession, id: Any) -> Optional[User]:
        query = select(User).options(
            selectinload(User.roles).selectinload(UserRole.role).selectinload(Role.permissions)
        ).where(User.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_multi(self, db: AsyncSession, *, skip: int = 0, limit: int = 100) -> List[User]:
        query = select(User).options(selectinload(User.roles)).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

user = CRUDUser(User)
