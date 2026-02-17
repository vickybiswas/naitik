"""
Pydantic schemas for Event matching OpenAPI spec.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


class EventStatusEnum(str, Enum):
    """Event status enum matching OpenAPI spec."""
    PLANNING = "planning"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class EventBase(BaseModel):
    """Base event schema."""
    name: str = Field(..., description="Event name", json_schema_extra={"example": "Annual Tech Summit 2024"})
    description: Optional[str] = Field(None, description="Event description", json_schema_extra={"example": "Global conference for tech leaders"})
    status: EventStatusEnum = Field(EventStatusEnum.PLANNING, description="Event lifecycle status", json_schema_extra={"example": "in-progress"})
    workflow_id: str = Field(..., description="Associated workflow template ID", json_schema_extra={"example": "workflow-conference-2024"})


class EventCreate(EventBase):
    """Schema for creating an event - matches OpenAPI requestBody."""
    id: Optional[str] = Field(None, description="Optional event ID")
    created_by: str = Field(..., description="User ID of event creator", json_schema_extra={"example": "user-001"})
    created_at: Optional[datetime] = Field(None, description="Event creation timestamp")


class Event(EventBase):
    """Event response schema matching OpenAPI spec."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Unique event identifier", json_schema_extra={"example": "event-2024-summit"})
    created_by: str = Field(..., description="User ID of event creator", json_schema_extra={"example": "user-001"})
    created_at: datetime = Field(..., description="Event creation timestamp", json_schema_extra={"example": "2024-01-01T00:00:00Z"})
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp", json_schema_extra={"example": "2024-01-15T10:30:00Z"})


class EventInDB(EventBase):
    """Internal event schema with all fields."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    created_by: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    deleted: bool = False
    deleted_at: Optional[datetime] = None
