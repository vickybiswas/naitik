"""
Users routes - matches OpenAPI /users endpoint.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session, get_current_user_id
from app.schemas.user import User
from app.crud import user as user_crud

router = APIRouter(tags=["Users"])


@router.get("/users", response_model=List[User], operation_id="listUsers")
async def list_users(
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    List all users.
    Maps to OpenAPI: GET /users
    """
    users = await user_crud.get_users(db)
    
    result = []
    for user in users:
        # Get primary role_id for user
        role_id = await user_crud.get_user_primary_role_id(db, user.id)
        result.append(User(
            id=str(user.id),
            email=user.email,
            name=user.name,
            role_id=role_id or "",
            created_at=user.created_at
        ))
    
    return result
