from typing import Any, List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.dependencies import get_db, get_current_user
from app.schemas.role import Role
from app.models.role import Role as RoleModel
from app.models.user import User

router = APIRouter()

@router.get("/roles", response_model=List[Role])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
) -> Any:
    # Need to fetch roles with permissions eagerly?
    # schema Role has 'permissions': list[str] (IDs).
    # model Role has 'permissions': relationship to Permission objects.
    # Pydantic will try to serialize Permission objects to str? No.
    # We need to map `role.permissions` (list of objects) to `[p.id for p in role.permissions]`.
    # Pydantic v2 'from_attributes' might not auto-map list[Object] to list[str] id.
    
    # We might need a validator in schema or manual mapping.
    # Let's check schema: `permissions: list[str]`.
    # It expects list of strings.
    # If we pass ORM object, it has `permissions` attribute which is list of `Permission` objects.
    # We should probably update the request query to load dependencies and then maybe simple lambda transform.
    
    # Actually, simpler to just let Pydantic handle it if we add a validator, 
    # OR change schema to accept list[PermissionSchema] and PermissionSchema has ID.
    # `openapi.json` says "permissions": ["perm-1", "perm-2"]. So it IS list of strings.
    
    # Let's do the query manually here for simplicity/accuracy or define a property on model.
    # Property on model is easiest.
    
    result = await db.execute(select(RoleModel).offset(skip).limit(limit))
    roles = result.scalars().all()
    
    # Convert manually to match schema if needed
    # Or rely on Pydantic Validator? 
    # Let's try adding specific Pydantic validator to Role schema in previous step? 
    # Too late, file written.
    
    # We will modify the response generation slightly.
    roles_out = []
    from sqlalchemy.orm import selectinload
    # re-query with eager load to be safe
    result = await db.execute(select(RoleModel).options(selectinload(RoleModel.permissions)).offset(skip).limit(limit))
    roles = result.scalars().all()

    for r in roles:
        roles_out.append({
            "id": r.id,
            "name": r.name,
            "access_level": r.access_level,
            "permissions": [p.id for p in r.permissions]
        })
        
    return roles_out
