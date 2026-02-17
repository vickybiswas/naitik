"""
Pydantic schemas for Audit matching OpenAPI spec.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


class AuditActionEnum(str, Enum):
    """Audit action enum matching OpenAPI spec."""
    CREATED = "created"
    STATUS_CHANGED = "status_changed"
    ASSIGNED = "assigned"
    COMMENT_ADDED = "comment_added"
    DELETED = "deleted"


class AuditBase(BaseModel):
    """Base audit schema."""
    task_id: str = Field(..., description="Associated task ID", json_schema_extra={"example": "task-001"})
    action: AuditActionEnum = Field(..., description="Type of action performed", json_schema_extra={"example": "status_changed"})
    user_id: str = Field(..., description="User who performed action", json_schema_extra={"example": "user-001"})
    old_value: Optional[str] = Field(None, description="Previous value before change", json_schema_extra={"example": "pending"})
    new_value: Optional[str] = Field(None, description="New value after change", json_schema_extra={"example": "in-progress"})
    remarks: Optional[str] = Field(None, description="Additional details about the change", json_schema_extra={"example": "Started working on venue booking"})


class AuditCreate(AuditBase):
    """Schema for creating an audit entry - matches OpenAPI POST requestBody."""
    pass


class Audit(AuditBase):
    """Audit response schema matching OpenAPI spec."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Unique audit log entry ID", json_schema_extra={"example": "audit-001"})
    timestamp: datetime = Field(..., description="Action timestamp", json_schema_extra={"example": "2024-01-15T10:30:00Z"})


class AuditInDB(AuditBase):
    """Internal audit schema with all fields."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    timestamp: datetime
