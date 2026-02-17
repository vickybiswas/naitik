"""
Roles routes - matches OpenAPI /roles endpoint.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session, get_current_user_id
from app.schemas.role import Role
from app.crud import role as role_crud

router = APIRouter(tags=["Roles"])


@router.get("/roles", response_model=List[Role], operation_id="listRoles")
async def list_roles(
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    List all roles.
    Maps to OpenAPI: GET /roles
    """
    roles = await role_crud.get_roles(db)
    
    result = []
    for role in roles:
        # Get permission IDs for role
        permission_ids = await role_crud.get_role_permission_ids(db, role.id)
        result.append(Role(
            id=str(role.id),
            name=role.name,
            access_level=role.access_level.value,
            permissions=permission_ids
        ))
    
    return result
