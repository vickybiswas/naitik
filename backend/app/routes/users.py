from typing import Any, List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.schemas.user import User
from app.models.user import User as UserModel
from app.crud.crud_user import user as user_crud

router = APIRouter()

@router.get("/users", response_model=List[User])
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
) -> Any:
    # Users should be able to see other users? Usually yes in this app.
    users = await user_crud.get_multi(db, skip=skip, limit=limit)
    return users

@router.get("/users/me", response_model=User)
async def read_user_me(
    current_user: UserModel = Depends(get_current_user),
) -> Any:
    return current_user
