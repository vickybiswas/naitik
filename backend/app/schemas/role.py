from uuid import UUID
from pydantic import BaseModel, ConfigDict
from .enums import AccessLevel, ResourceType, ActionType

class PermissionBase(BaseModel):
    resource: str
    action: str

class PermissionCreate(PermissionBase):
    pass

class Permission(PermissionBase):
    id: UUID

    model_config = ConfigDict(from_attributes=True)

class RoleBase(BaseModel):
    name: str
    access_level: AccessLevel

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    name: str | None = None
    access_level: AccessLevel | None = None
    permissions: list[UUID] | None = None

class Role(RoleBase):
    id: UUID
    permissions: list[UUID] # List of permission IDs

    model_config = ConfigDict(from_attributes=True)
