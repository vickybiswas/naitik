from pydantic import BaseModel, ConfigDict
from .enums import AccessLevel, ResourceType, ActionType

class Permission(BaseModel):
    id: str
    resource: ResourceType
    action: ActionType

    model_config = ConfigDict(from_attributes=True)

class Role(BaseModel):
    id: str
    name: str
    access_level: AccessLevel
    permissions: list[str] # List of permission IDs

    model_config = ConfigDict(from_attributes=True)
