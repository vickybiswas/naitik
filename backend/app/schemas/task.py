from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from .enums import TaskStatus, TaskPriority

class TaskBase(BaseModel):
    name: str
    event_id: UUID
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
    dependencies: list[UUID] = [] # List of task IDs
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
