"""
RBAC service for permission checking.
"""
from typing import List, Set, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import role as role_crud
from app.models import RoleAccessLevel


class RBACService:
    """Service for Role-Based Access Control checks."""
    
    @staticmethod
    async def get_user_permissions(
        db: AsyncSession,
        user_id: UUID,
        event_id: UUID = None
    ) -> Set[str]:
        """
        Get all effective permissions for a user.
        Unions global roles with event-scoped roles.
        """
        user_roles = await role_crud.get_user_roles(db, user_id, event_id)
        permissions = set()
        
        for user_role in user_roles:
            if user_role.role:
                for rp in user_role.role.role_permissions:
                    if rp.permission:
                        # Permission key format: "resource:action"
                        perm_key = f"{rp.permission.resource}:{rp.permission.action}"
                        permissions.add(perm_key)
        
        return permissions
    
    @staticmethod
    async def check_permission(
        db: AsyncSession,
        user_id: UUID,
        resource: str,
        action: str,
        event_id: UUID = None
    ) -> bool:
        """
        Check if user has specific permission.
        """
        permissions = await RBACService.get_user_permissions(db, user_id, event_id)
        perm_key = f"{resource}:{action}"
        return perm_key in permissions
    
    @staticmethod
    async def is_global_admin(db: AsyncSession, user_id: UUID) -> bool:
        """
        Check if user has global admin access.
        """
        user_roles = await role_crud.get_user_roles(db, user_id)
        
        for user_role in user_roles:
            if user_role.role and user_role.role.access_level == RoleAccessLevel.GLOBAL:
                return True
        
        return False
    
    @staticmethod
    async def get_user_access_level(
        db: AsyncSession,
        user_id: UUID,
        event_id: UUID = None
    ) -> str:
        """
        Get user's highest access level (global > event > view-only).
        """
        user_roles = await role_crud.get_user_roles(db, user_id, event_id)
        
        has_global = False
        has_event = False
        has_view_only = False
        
        for user_role in user_roles:
            if user_role.role:
                if user_role.role.access_level == RoleAccessLevel.GLOBAL:
                    has_global = True
                elif user_role.role.access_level == RoleAccessLevel.EVENT:
                    has_event = True
                elif user_role.role.access_level == RoleAccessLevel.VIEW_ONLY:
                    has_view_only = True
        
        if has_global:
            return "global"
        elif has_event:
            return "event"
        elif has_view_only:
            return "view-only"
        else:
            return "none"
    
    @staticmethod
    async def can_access_event(
        db: AsyncSession,
        user_id: UUID,
        event_id: UUID
    ) -> bool:
        """
        Check if user can access an event.
        """
        # Global admins can access any event
        if await RBACService.is_global_admin(db, user_id):
            return True
        
        # Check event membership
        from app.crud import event as event_crud
        event = await event_crud.get_event(db, event_id)
        
        if not event:
            return False
        
        # Creator can access
        if event.created_by == user_id:
            return True
        
        # Check membership
        for membership in event.event_memberships:
            if membership.user_id == user_id:
                return True
        
        return False
    
    @staticmethod
    async def can_modify_task(
        db: AsyncSession,
        user_id: UUID,
        task_id: UUID,
        action: str = "update"
    ) -> bool:
        """
        Check if user can modify a task.
        """
        from app.crud import task as task_crud
        
        task = await task_crud.get_task(db, task_id)
        if not task:
            return False
        
        # Global admins can modify any task (except DONE)
        if await RBACService.is_global_admin(db, user_id):
            return True
        
        # Assigned user can modify
        if task.assigned_user_id == user_id:
            return True
        
        # Check permission
        return await RBACService.check_permission(
            db, user_id, "task", action, task.event_id
        )


rbac_service = RBACService()
