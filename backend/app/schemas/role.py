"""
Pydantic schemas for Role and Permission matching OpenAPI spec.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


class AccessLevel(str, Enum):
    """Access level enum matching OpenAPI spec."""
    GLOBAL = "global"
    EVENT = "event"
    VIEW_ONLY = "view-only"


class ResourceType(str, Enum):
    """Resource type enum matching OpenAPI spec."""
    TASK = "task"
    WORKFLOW = "workflow"
    ROLE = "role"
    EVENT = "event"
    AUDIT = "audit"
    NOTIFICATION = "notification"


class ActionType(str, Enum):
    """Action type enum matching OpenAPI spec."""
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"


class PermissionBase(BaseModel):
    """Base permission schema."""
    resource: ResourceType = Field(..., description="Resource type", json_schema_extra={"example": "task"})
    action: ActionType = Field(..., description="Action allowed on resource", json_schema_extra={"example": "create"})


class PermissionCreate(PermissionBase):
    """Schema for creating a permission."""
    permission_key: Optional[str] = None


class Permission(PermissionBase):
    """Permission response schema matching OpenAPI spec."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Unique permission identifier", json_schema_extra={"example": "perm-create-tasks"})


class RoleBase(BaseModel):
    """Base role schema."""
    name: str = Field(..., description="Human-readable role name", json_schema_extra={"example": "Event Manager"})
    access_level: AccessLevel = Field(..., description="Scope of access", json_schema_extra={"example": "event"})


class RoleCreate(RoleBase):
    """Schema for creating a role."""
    permissions: List[str] = Field(default=[], description="List of permission IDs")


class Role(RoleBase):
    """Role response schema matching OpenAPI spec."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Unique role identifier", json_schema_extra={"example": "role-event-manager"})
    permissions: List[str] = Field(
        ...,
        description="List of permission IDs",
        json_schema_extra={"example": ["perm-create-tasks", "perm-edit-tasks", "perm-view-audit"]}
    )


class RoleInDB(RoleBase):
    """Internal role schema with all fields."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    created_at: datetime
    deleted: bool = False
