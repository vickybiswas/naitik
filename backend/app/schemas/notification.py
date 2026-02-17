"""
Pydantic schemas for Notification matching OpenAPI spec.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


class NotificationTypeEnum(str, Enum):
    """Notification type enum matching OpenAPI spec."""
    TASK_ASSIGNED = "task_assigned"
    TASK_COMPLETED = "task_completed"
    STATUS_CHANGED = "status_changed"
    DEPENDENCY_READY = "dependency_ready"
    URGENT_UPDATE = "urgent_update"


class NotificationBase(BaseModel):
    """Base notification schema."""
    type: NotificationTypeEnum = Field(..., description="Notification type", json_schema_extra={"example": "task_assigned"})
    task_id: Optional[str] = Field(None, description="Related task ID if applicable", json_schema_extra={"example": "task-001"})
    user_id: str = Field(..., description="User receiving notification", json_schema_extra={"example": "user-001"})
    title: Optional[str] = Field(None, description="Notification title", json_schema_extra={"example": "New Task Assigned"})
    message: Optional[str] = Field(None, description="Notification message", json_schema_extra={"example": "You have been assigned to 'Book Venue' task"})


class NotificationCreate(NotificationBase):
    """Schema for creating a notification."""
    pass


class Notification(NotificationBase):
    """Notification response schema matching OpenAPI spec."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Unique notification ID", json_schema_extra={"example": "notif-001"})
    read: bool = Field(False, description="Whether notification has been read", json_schema_extra={"example": False})
    created_at: datetime = Field(..., description="Notification timestamp", json_schema_extra={"example": "2024-01-15T10:30:00Z"})


class NotificationUpdate(BaseModel):
    """Schema for updating a notification."""
    read: Optional[bool] = Field(None, description="Mark notification as read")
