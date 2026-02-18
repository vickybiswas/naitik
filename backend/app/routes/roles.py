from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.schemas.role import Role, RoleCreate, RoleUpdate, Permission, PermissionCreate
from app.models.role import Role as RoleModel
from app.models.user import User as UserModel
from app.schemas.enums import ResourceType, ActionType
from app.core.dependencies import get_db, get_current_user, PermissionChecker, AdminRequired
from app.crud.crud_role import role as role_crud

router = APIRouter()

@router.get("/roles", response_model=List[Role])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
    _ = Depends(PermissionChecker(ResourceType.ROLE, ActionType.READ))
) -> Any:
    """
    List all roles with their permissions.
    """
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(RoleModel)
        .options(selectinload(RoleModel.permissions))
        .offset(skip).limit(limit)
    )
    roles = result.scalars().all()
    
    roles_out = []
    for r in roles:
        roles_out.append({
            "id": r.id,
            "name": r.name,
            "access_level": r.access_level,
            "permissions": [p.id for p in r.permissions]
        })
    return roles_out

@router.post("/roles", response_model=Role, status_code=201)
async def create_role(
    role_in: RoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.ROLE, ActionType.CREATE))
) -> Any:
    """
    Create a new role.
    """
    role = await role_crud.create(db, obj_in=role_in)
    return {
        "id": role.id,
        "name": role.name,
        "access_level": role.access_level,
        "permissions": []
    }

@router.patch("/roles/{id}", response_model=Role)
async def update_role(
    id: UUID,
    role_in: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.ROLE, ActionType.UPDATE))
) -> Any:
    """
    Update a role and its permissions.
    """
    role = await role_crud.get(db, id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    # Handle permissions separately if provided
    if role_in.permissions is not None:
        from app.models.role import Permission as PermissionModel, RolePermission
        # Clear existing
        await db.execute(
            RoleModel.__table__.delete().where(RolePermission.role_id == id)
        )
        # Add new
        for p_id in role_in.permissions:
            db.add(RolePermission(role_id=id, permission_id=p_id))
    
    # Update other fields
    update_data = role_in.model_dump(exclude={"permissions"}, exclude_unset=True)
    role = await role_crud.update(db, db_obj=role, obj_in=update_data)
    
    # Refresh to get permissions
    await db.refresh(role)
    return {
        "id": role.id,
        "name": role.name,
        "access_level": role.access_level,
        "permissions": [p.id for p in role.permissions]
    }

@router.delete("/roles/{id}", status_code=204, response_class=Response, response_model=None)
async def delete_role(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.ROLE, ActionType.DELETE))
) -> Any:
    """
    Delete a role.
    """
    await role_crud.remove(db, id=id)
    return Response(status_code=204)

@router.get("/permissions", response_model=List[Permission])
async def list_permissions(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.PERMISSION, ActionType.READ))
) -> Any:
    """
    List all available permissions.
    """
    from app.models.role import Permission as PermissionModel
    result = await db.execute(select(PermissionModel))
    return result.scalars().all()
