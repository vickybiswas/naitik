from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from .enums import TaskStatus, TaskPriority

class TaskBase(BaseModel):
    name: str
    description: str | None = None
    status: TaskStatus = TaskStatus.PENDING
    assigned_user_id: str | None = None # UUID as str from frontend or null
    role_id: str
    priority: TaskPriority = TaskPriority.MEDIUM
    remarks: str | None = None

class TaskCreate(TaskBase):
    pass # Event ID handled by backend instantiation usually, but if manual creation allowed?
    # OpenAPI for POST /tasks is not defined in the provided snippet (only GET /tasks and PUT /tasks/{id}).
    # Actually, Tasks are instantiated by Event creation.
    # PUT /tasks/{id} is the main mutation.

class TaskUpdate(BaseModel):
    status: TaskStatus | None = None
    remarks: str | None = None
    assigned_user_id: str | None = None

class Task(TaskBase):
    id: str
    event_id: str
    dependencies: list[str] = [] # List of task IDs
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
