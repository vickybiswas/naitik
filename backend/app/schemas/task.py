from typing import Any
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, field_validator
from .enums import TaskStatus, TaskPriority

class TaskBase(BaseModel):
    name: str
    event_id: UUID
    workflow_node_id: UUID | None = None
    description: str | None = None
    status: TaskStatus = TaskStatus.PENDING
    assigned_user_id: UUID | None = None
    role_id: UUID
    priority: TaskPriority = TaskPriority.MEDIUM
    remarks: str | None = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    status: TaskStatus | None = None
    remarks: str | None = None
    assigned_user_id: UUID | None = None

class Task(TaskBase):
    id: UUID
    dependencies: list[UUID] = [] # List of task IDs
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

    @field_validator('dependencies', mode='before')
    @classmethod
    def extract_dependency_ids(cls, v: Any) -> list[UUID]:
        if not v:
            return []
        # If v is a list of Task objects (ORM), extract IDs
        # We check integrity by looking for .id attribute
        return [item.id if hasattr(item, 'id') else item for item in v]
