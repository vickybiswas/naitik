"""
CRUD operations for Role and Permission models.
"""
from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Role, Permission, RolePermission, UserRole


async def get_role(db: AsyncSession, role_id: UUID) -> Optional[Role]:
    """Get role by ID with permissions eagerly loaded."""
    result = await db.execute(
        select(Role)
        .options(selectinload(Role.role_permissions).selectinload(RolePermission.permission))
        .where(Role.id == role_id, Role.deleted == False)
    )
    return result.scalar_one_or_none()


async def get_roles(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Role]:
    """Get all roles with permissions eagerly loaded."""
    result = await db.execute(
        select(Role)
        .options(selectinload(Role.role_permissions).selectinload(RolePermission.permission))
        .where(Role.deleted == False)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def create_role(
    db: AsyncSession,
    name: str,
    access_level: str,
    permission_ids: List[UUID] = None
) -> Role:
    """Create a new role with permissions."""
    from app.models import RoleAccessLevel
    role = Role(
        name=name,
        access_level=RoleAccessLevel(access_level)
    )
    db.add(role)
    await db.flush()
    
    if permission_ids:
        for perm_id in permission_ids:
            rp = RolePermission(role_id=role.id, permission_id=perm_id)
            db.add(rp)
        await db.flush()
    
    return role


async def get_permission(db: AsyncSession, permission_id: UUID) -> Optional[Permission]:
    """Get permission by ID."""
    result = await db.execute(
        select(Permission)
        .where(Permission.id == permission_id, Permission.deleted == False)
    )
    return result.scalar_one_or_none()


async def get_permissions(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Permission]:
    """Get all permissions."""
    result = await db.execute(
        select(Permission)
        .where(Permission.deleted == False)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def create_permission(
    db: AsyncSession,
    permission_key: str,
    resource: str,
    action: str
) -> Permission:
    """Create a new permission."""
    permission = Permission(
        permission_key=permission_key,
        resource=resource,
        action=action
    )
    db.add(permission)
    await db.flush()
    return permission


async def get_role_permission_ids(db: AsyncSession, role_id: UUID) -> List[str]:
    """Get permission IDs for a role."""
    result = await db.execute(
        select(RolePermission.permission_id)
        .where(RolePermission.role_id == role_id)
    )
    return [str(row[0]) for row in result.all()]


async def get_user_roles(db: AsyncSession, user_id: UUID, event_id: UUID = None) -> List[UserRole]:
    """Get user roles, optionally filtered by event."""
    query = select(UserRole).options(
        selectinload(UserRole.role).selectinload(Role.role_permissions).selectinload(RolePermission.permission)
    ).where(UserRole.user_id == user_id)
    
    if event_id:
        # Get both global roles (event_id=None) and event-specific roles
        query = query.where((UserRole.event_id == None) | (UserRole.event_id == event_id))
    
    result = await db.execute(query)
    return list(result.scalars().all())


async def assign_role_to_user(
    db: AsyncSession,
    user_id: UUID,
    role_id: UUID,
    event_id: UUID = None
) -> UserRole:
    """Assign a role to a user, optionally scoped to an event."""
    user_role = UserRole(user_id=user_id, role_id=role_id, event_id=event_id)
    db.add(user_role)
    await db.flush()
    return user_role
