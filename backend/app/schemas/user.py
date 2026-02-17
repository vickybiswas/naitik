"""
Pydantic schemas for User matching OpenAPI spec.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, ConfigDict


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr = Field(..., description="User email address", json_schema_extra={"example": "alice@naitik.com"})
    name: str = Field(..., description="User full name", json_schema_extra={"example": "Alice Johnson"})


class UserCreate(UserBase):
    """Schema for creating a user."""
    id: Optional[str] = Field(None, description="Optional user ID (UUID)")


class User(UserBase):
    """User response schema matching OpenAPI spec."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Unique user identifier", json_schema_extra={"example": "user-001"})
    role_id: str = Field(..., description="Primary role assigned to user", json_schema_extra={"example": "role-event-manager"})
    created_at: datetime = Field(..., description="Account creation timestamp", json_schema_extra={"example": "2024-01-15T10:30:00Z"})


class UserInDB(UserBase):
    """Internal user schema with all fields."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    created_at: datetime
    deleted: bool = False
    deleted_at: Optional[datetime] = None
