"""
Pydantic schemas for Task matching OpenAPI spec.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


class TaskStatusEnum(str, Enum):
    """Task status enum matching OpenAPI spec."""
    PENDING = "pending"
    IN_PROGRESS = "in-progress"
    ON_HOLD = "on-hold"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriorityEnum(str, Enum):
    """Task priority enum matching OpenAPI spec."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaskBase(BaseModel):
    """Base task schema."""
    name: str = Field(..., description="Task name", json_schema_extra={"example": "Book Venue"})
    description: Optional[str] = Field(None, description="Task description", json_schema_extra={"example": "Secure venue for 500+ attendees"})
    priority: Optional[TaskPriorityEnum] = Field(TaskPriorityEnum.MEDIUM, description="Task priority level", json_schema_extra={"example": "high"})


class TaskCreate(TaskBase):
    """Schema for creating a task."""
    event_id: str = Field(..., description="Associated event ID")
    role_id: Optional[str] = Field(None, description="Role required to complete task")
    assigned_user_id: Optional[str] = Field(None, description="User assigned to task")
    dependencies: Optional[List[str]] = Field(default=[], description="List of task IDs that must complete first")


class TaskUpdate(BaseModel):
    """Schema for updating a task - matches OpenAPI PUT requestBody."""
    status: Optional[TaskStatusEnum] = Field(None, description="Task status", json_schema_extra={"example": "in-progress"})
    remarks: Optional[str] = Field(None, description="Status update remarks")
    assigned_user_id: Optional[str] = Field(None, description="User to assign task to")


class Task(TaskBase):
    """Task response schema matching OpenAPI spec."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Unique task identifier", json_schema_extra={"example": "task-001"})
    event_id: str = Field(..., description="Associated event ID", json_schema_extra={"example": "event-2024-summit"})
    status: TaskStatusEnum = Field(..., description="Task status", json_schema_extra={"example": "in-progress"})
    assigned_user_id: Optional[str] = Field(None, description="User currently assigned to task", json_schema_extra={"example": "user-001"})
    role_id: Optional[str] = Field(None, description="Role required to complete task", json_schema_extra={"example": "role-event-manager"})
    dependencies: List[str] = Field(default=[], description="List of task IDs that must complete first", json_schema_extra={"example": []})
    remarks: Optional[str] = Field(None, description="Latest status update remarks", json_schema_extra={"example": "Awaiting final confirmation from venue"})
    created_at: datetime = Field(..., description="Task creation timestamp", json_schema_extra={"example": "2024-01-01T00:00:00Z"})
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp", json_schema_extra={"example": "2024-01-15T10:30:00Z"})


class TaskInDB(TaskBase):
    """Internal task schema with all fields."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    event_id: str
    workflow_node_id: str
    status: TaskStatusEnum
    assigned_user_id: Optional[str] = None
    role_id: Optional[str] = None
    remarks: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    deleted: bool = False
    deleted_at: Optional[datetime] = None
