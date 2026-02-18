from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import User, UserCreate, UserUpdate
from app.schemas.enums import ResourceType, ActionType
from app.core.dependencies import get_db, get_current_user, PermissionChecker
from app.models.user import User as UserModel
from app.crud.crud_user import user as user_crud

router = APIRouter()

@router.get("/users", response_model=List[User])
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
    _ = Depends(PermissionChecker(ResourceType.USER, ActionType.READ))
) -> Any:
    """
    List all users.
    """
    users = await user_crud.get_multi(db, skip=skip, limit=limit)
    return users

@router.post("/users", response_model=User, status_code=201)
async def create_user(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.USER, ActionType.CREATE))
) -> Any:
    """
    Create a new user.
    """
    user = await user_crud.create(db, obj_in=user_in)
    return user

@router.get("/users/me", response_model=User)
async def read_user_me(
    current_user: UserModel = Depends(get_current_user),
) -> Any:
    """
    Get current user profile.
    """
    return current_user

@router.patch("/users/{id}", response_model=User)
async def update_user(
    id: str,
    user_in: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
) -> Any:
    """
    Update a user. Admin or Self.
    """
    # Check if admin OR updating self
    if str(current_user.id) != id:
        # If not self, must have USER:UPDATE permission
        checker = PermissionChecker(ResourceType.USER, ActionType.UPDATE)
        await checker(current_user, db)
    
    user = await user_crud.get(db, id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = await user_crud.update(db, db_obj=user, obj_in=user_in)
    return user

@router.delete("/users/{id}", status_code=204, response_class=Response, response_model=None)
async def delete_user(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.USER, ActionType.DELETE))
) -> Any:
    """
    Delete a user. Admin only.
    """
    user = await user_crud.get(db, id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await user_crud.remove(db, id=id)
    return Response(status_code=204)
